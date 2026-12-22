from odoo import models, fields, api
from odoo.exceptions import UserError

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    # 1. CAMPO INVERSO (PUENTE)
    consolidated_picking_ids = fields.Many2many(
        'stock.picking',
        'stock_picking_sale_order_rel', 
        'sale_order_id',                
        'picking_id',                   
        string="Entregas Consolidadas"
    )

    # 2. ESTADO DE ENTREGA
    delivery_status = fields.Selection([
        ('pending', 'Pendiente'),
        ('full', 'Completo')
    ], string="Estado de Entrega", 
       compute="_compute_delivery_status", 
       store=True,
       help="Indica si el pedido se ha entregado en su totalidad.")

    @api.depends('order_line.qty_delivered', 'order_line.product_uom_qty')
    def _compute_delivery_status(self):
        for order in self:
            valid_lines = order.order_line.filtered(lambda l: not l.display_type)
            if not valid_lines:
                order.delivery_status = 'pending'
                continue
            all_delivered = all(line.qty_delivered >= line.product_uom_qty for line in valid_lines)
            order.delivery_status = 'full' if all_delivered else 'pending'

    # -------------------------------------------------------------------------
    # 3. SMART BUTTON (CONTADOR Y ACCIÓN)
    # -------------------------------------------------------------------------
    
    # Redefinimos el campo delivery_count
    delivery_count = fields.Integer(string='Entregas', compute='_compute_delivery_count')

    @api.depends('picking_ids', 'consolidated_picking_ids')
    def _compute_delivery_count(self):
        for order in self:
            if not order.id:
                order.delivery_count = 0
                continue
            
            # Usamos search_count para máxima precisión
            order.delivery_count = self.env['stock.picking'].search_count([
                '|',
                ('sale_id', '=', order.id),
                ('sale_order_ids', 'in', order.id)
            ])

    def action_view_delivery(self):
        """
        Acción al hacer clic en el camioncito.
        REESCRITA TOTALMENTE: No llamamos a super() para evitar IndexError
        cuando no hay pickings estándar.
        """
        self.ensure_one()
        
        # 1. Obtenemos TODOS los albaranes (Unión de conjuntos)
        # Esto junta los albaranes normales + los consolidados
        all_pickings = self.picking_ids | self.consolidated_picking_ids
        
        # 2. Construimos la acción manualmente (imitando lo que hace Odoo pero con nuestros datos)
        action = self.env["ir.actions.actions"]._for_xml_id("stock.action_picking_tree_all")
        
        # 3. Filtramos: Si hay más de uno, lista. Si es uno, formulario.
        if len(all_pickings) > 1:
            action['domain'] = [('id', 'in', all_pickings.ids)]
        elif len(all_pickings) == 1:
            form_view = [(self.env.ref('stock.view_picking_form').id, 'form')]
            if 'views' in action:
                action['views'] = form_view + [(state,view) for state,view in action['views'] if view != 'form']
            else:
                action['views'] = form_view
            action['res_id'] = all_pickings.id
        
        # 4. Contexto por defecto (para crear nuevos desde ahí si fuera necesario)
        action['context'] = dict(self.env.context, default_sale_id=self.id)
        
        return action

    # -------------------------------------------------------------------------
    # 4. ESTRATEGIA "DOBLE CANDADO"
    # -------------------------------------------------------------------------
    def _action_launch_stock_rule(self, previous_product_uom_qty=False):
        return True

    def action_confirm(self):
        res = super(SaleOrder, self).action_confirm()
        for order in self:
            auto_pickings = order.picking_ids.filtered(
                lambda p: p.state not in ('done', 'cancel') and not p.sale_order_ids
            )
            if auto_pickings:
                auto_pickings.action_cancel()
                auto_pickings.unlink()
        return res

    # -------------------------------------------------------------------------
    # 5. WIZARD DE CONSOLIDACIÓN
    # -------------------------------------------------------------------------
    def action_consolidate_picking(self):
        if not self: return

        partner = self[0].partner_shipping_id
        warehouse = self[0].warehouse_id
        
        if any(so.partner_shipping_id != partner for so in self):
            raise UserError("Error: Todos los pedidos deben ser para la misma dirección de entrega.")
        if not warehouse or any(so.warehouse_id != warehouse for so in self):
            raise UserError("Error: Todos los pedidos deben pertenecer al mismo almacén.")
        if any(so.state != 'sale' for so in self):
            raise UserError("Error: Solo se pueden consolidar pedidos confirmados.")

        wizard_lines = []
        for order in self:
            for line in order.order_line.filtered(lambda l: not l.display_type and l.product_id.type != 'service'):
                qty_remaining = line.product_uom_qty - line.qty_delivered
                
                if qty_remaining > 0:
                    wizard_lines.append((0, 0, {
                        'order_id': order.id,
                        'sale_line_id': line.id,
                        'product_id': line.product_id.id,
                        'product_uom_id': line.product_uom_id.id,
                        'qty_demand': line.product_uom_qty,
                        'qty_already_delivered': line.qty_delivered,
                        'qty_to_consolidate': qty_remaining,
                        'to_process': False
                    }))

        if not wizard_lines:
            raise UserError("No hay productos pendientes de entrega en los pedidos seleccionados.")

        return {
            'name': 'Consolidar Pedidos',
            'type': 'ir.actions.act_window',
            'res_model': 'sale.order.consolidation.wizard',
            'view_mode': 'form',
            'target': 'new',
            'context': {
                'dialog_size': 'large',
                'default_partner_id': partner.id,
                'default_warehouse_id': warehouse.id,
                'default_line_ids': wizard_lines,
            }
        }

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    line_number = fields.Integer(
        string="#", 
        compute="_compute_line_number",
        help="Número secuencial de línea"
    )

    @api.depends('order_id.order_line', 'sequence')
    def _compute_line_number(self):
        for line in self:
            if not line.order_id:
                line.line_number = 0
                continue
            current_lines = line.order_id.order_line.sorted(key=lambda l: l.sequence)
            try:
                line.line_number = list(current_lines).index(line) + 1
            except ValueError:
                line.line_number = 0