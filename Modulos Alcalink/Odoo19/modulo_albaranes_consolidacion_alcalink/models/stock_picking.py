from odoo import models, fields, api
from odoo.exceptions import UserError

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    # Campo cabecera (Tags de colores para pedidos consolidados)
    sale_order_ids = fields.Many2many(
        'sale.order',
        'stock_picking_sale_order_rel',
        'picking_id',
        'sale_order_id',
        string="Pedidos Consolidados"
    )

    @api.depends('move_ids.sale_line_id.order_id', 'sale_order_ids')
    def _compute_sale_id(self):
        """
        Calcula el pedido principal. Si hay consolidados, toma el primero de la lista.
        """
        for picking in self:
            if picking.sale_order_ids:
                picking.sale_id = picking.sale_order_ids[0]
            else:
                orders = picking.move_ids.sale_line_id.order_id
                picking.sale_id = orders[:1]
    
    # Campo de formato vinculado al cliente
    delivery_format_id = fields.Many2one(
        'delivery.print.format', 
        string="Formato de Impresión",
        compute="_compute_delivery_format",
        store=True,
        readonly=False
    )

    @api.depends('partner_id')
    def _compute_delivery_format(self):
        for picking in self:
            picking.delivery_format_id = picking.partner_id.delivery_format_id

    # -------------------------------------------------------------------------
    # ESTADO DE PAGO DE LA FACTURA (COMPUTADO)
    # -------------------------------------------------------------------------
    invoice_payment_state = fields.Selection([
        ('not_paid', 'No Pagado'),
        ('in_payment', 'En Proceso'),
        ('paid', 'Pagado'),
        ('partial', 'Parcial'),
        ('reversed', 'Revertido'),
        ('no_invoice', 'Sin Facturar')
    ], string="Estado Factura", compute="_compute_invoice_payment_state")

    def _compute_invoice_payment_state(self):
        for picking in self:
            # Buscamos facturas relacionadas a través de las líneas de venta
            related_invoices = picking.move_ids.sale_line_id.invoice_lines.move_id.filtered(
                lambda m: m.move_type == 'out_invoice' and m.state == 'posted'
            )

            if not related_invoices:
                picking.invoice_payment_state = 'no_invoice'
                continue

            # Lógica de prioridad visual
            states = related_invoices.mapped('payment_state')
            
            if 'not_paid' in states:
                picking.invoice_payment_state = 'not_paid'
            elif 'partial' in states:
                picking.invoice_payment_state = 'partial'
            elif 'in_payment' in states:
                picking.invoice_payment_state = 'in_payment'
            elif all(s == 'paid' or s == 'reversed' for s in states):
                picking.invoice_payment_state = 'paid'
            else:
                picking.invoice_payment_state = states[0] if states else 'no_invoice'

    # -------------------------------------------------------------------------
    # FACTURACIÓN MASIVA E INTELIGENTE
    # -------------------------------------------------------------------------
    def action_create_invoice(self):
        pickings_to_invoice = self.filtered(lambda p: p.state == 'done')
        if not pickings_to_invoice:
            raise UserError("Solo puedes facturar albaranes validados ('Hecho').")

        grouped_pickings = {}
        for picking in pickings_to_invoice:
            partner = picking.partner_id
            if partner not in grouped_pickings:
                grouped_pickings[partner] = self.env['stock.picking']
            grouped_pickings[partner] |= picking

        invoices_created = self.env['account.move']

        for partner, pickings in grouped_pickings.items():
            invoice_lines = []
            
            # Ordenamos los albaranes por nombre
            for picking in pickings.sorted(key=lambda p: p.name):
                
                # NIVEL 1: CABECERA DE ALBARÁN
                invoice_lines.append((0, 0, {
                    'display_type': 'line_section',
                    'name': f"Albarán: {picking.name}", 
                    'product_id': False,
                    'account_id': False,
                    'quantity': 0,
                    'price_unit': 0,
                }))

                moves_by_order = {}
                sorted_moves = picking.move_ids.sorted(key=lambda m: (m.sale_line_id.order_id.id, m.sequence))
                
                for move in sorted_moves:
                    if not move.sale_line_id: continue
                    order = move.sale_line_id.order_id
                    if order not in moves_by_order: moves_by_order[order] = []
                    moves_by_order[order].append(move)

                for order, moves in moves_by_order.items():
                    
                    # NIVEL 2: CABECERA DE PEDIDO
                    date_str = order.date_order.strftime('%d/%m/%Y') if order.date_order else ''
                    invoice_lines.append((0, 0, {
                        'display_type': 'line_note',
                        'name': f"Pedido: {order.name} - Fecha: {date_str}",
                        'product_id': False,
                        'account_id': False,
                        'quantity': 0,
                        'price_unit': 0,
                    }))

                    # NIVEL 3: PRODUCTOS
                    for move in moves:
                        sol = move.sale_line_id
                        account = sol.product_id.property_account_income_id or sol.product_id.categ_id.property_account_income_categ_id
                        if not account:
                            raise UserError(f"Define la cuenta de ingresos para: {sol.product_id.name}")

                        # ID Visual del albarán
                        prefix = f"[{move.picking_line_number}] " if move.picking_line_number else ""
                        final_name = f"{prefix}{sol.name or move.product_id.name}"

                        invoice_lines.append((0, 0, {
                            'product_id': move.product_id.id,
                            'quantity': move.quantity,
                            'price_unit': sol.price_unit,
                            'discount': sol.discount,
                            'tax_ids': [(6, 0, sol.tax_ids.ids)],
                            'sale_line_ids': [(6, 0, [sol.id])],
                            'name': final_name,
                            'account_id': account.id,
                        }))

            if not invoice_lines:
                 continue

            origin_names = ", ".join(pickings.mapped('name'))

            invoice_vals = {
                'move_type': 'out_invoice',
                'partner_id': partner.id,
                'invoice_origin': origin_names, 
                'ref': origin_names,
                'invoice_line_ids': invoice_lines,
                'currency_id': pickings[0].sale_id.currency_id.id if pickings[0].sale_id else self.env.company.currency_id.id,
                'fiscal_position_id': partner.property_account_position_id.id,
                'invoice_format_id': partner.invoice_format_id.id, # Heredamos formato factura
            }
            
            new_invoice = self.env['account.move'].create(invoice_vals)
            invoices_created |= new_invoice

        if not invoices_created:
            raise UserError("No se generaron facturas.")

        action = {
            'name': 'Facturas Creadas',
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'context': {'create': False},
        }
        if len(invoices_created) == 1:
            action['view_mode'] = 'form'
            action['res_id'] = invoices_created.id
        else:
            action['view_mode'] = 'list,form'
            action['domain'] = [('id', 'in', invoices_created.ids)]
            
        return action


class StockMove(models.Model):
    _inherit = 'stock.move'

    # CONTADOR PROPIO DEL ALBARÁN (1, 2, 3...)
    picking_line_number = fields.Integer(
        string="#", 
        compute="_compute_picking_line_number",
        help="Número secuencial de línea en el albarán"
    )

    @api.depends('picking_id.move_ids', 'sequence')
    def _compute_picking_line_number(self):
        for move in self:
            if not move.picking_id:
                move.picking_line_number = 0
                continue
            current_moves = move.picking_id.move_ids.sorted(key=lambda m: m.sequence)
            try:
                move.picking_line_number = list(current_moves).index(move) + 1
            except ValueError:
                move.picking_line_number = 0

    # 1. PEDIDO (Many2one)
    so_name = fields.Many2one(
        'sale.order',
        related='sale_line_id.order_id',
        string="Pedido",
        store=False, 
        readonly=True
    )

    # 2. FECHA
    so_date = fields.Datetime(
        related='sale_line_id.order_id.date_order',
        string="Fecha",
        store=False, 
        readonly=True
    )

    # 3. REFERENCIA (Apunta a la del Pedido)
    so_ref = fields.Char(
        related='sale_line_id.order_id.client_order_ref',
        string="Ref. Cliente",
        store=False, 
        readonly=True
    )