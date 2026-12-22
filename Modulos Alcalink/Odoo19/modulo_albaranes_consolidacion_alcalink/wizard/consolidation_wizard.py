from odoo import models, fields, api
from odoo.exceptions import UserError

class ConsolidationWizard(models.TransientModel):
    _name = 'sale.order.consolidation.wizard'
    _description = 'Asistente de Consolidación de Albaranes'

    partner_id = fields.Many2one('res.partner', string="Cliente", readonly=True)
    warehouse_id = fields.Many2one('stock.warehouse', string="Almacén", readonly=True)
    line_ids = fields.One2many('sale.order.consolidation.line', 'wizard_id', string="Líneas")

    mass_order_id = fields.Many2one('sale.order', string="Selección Rápida por Pedido", 
                                    domain="[('id', 'in', available_order_ids)]")
    
    available_order_ids = fields.Many2many('sale.order', compute='_compute_available_orders')

    @api.depends('line_ids')
    def _compute_available_orders(self):
        for wiz in self:
            wiz.available_order_ids = wiz.line_ids.mapped('order_id')

    def action_mass_select(self):
        if self.mass_order_id:
            lines_to_mark = self.line_ids.filtered(lambda l: l.order_id == self.mass_order_id)
            lines_to_mark.to_process = True
        return {'type': 'ir.actions.act_window', 'res_model': self._name, 'res_id': self.id, 'view_mode': 'form', 'target': 'new'}

    def action_mass_deselect(self):
        if self.mass_order_id:
            lines_to_mark = self.line_ids.filtered(lambda l: l.order_id == self.mass_order_id)
            lines_to_mark.to_process = False
        return {'type': 'ir.actions.act_window', 'res_model': self._name, 'res_id': self.id, 'view_mode': 'form', 'target': 'new'}

    def action_create_picking(self):
        self.ensure_one()
        
        selected_lines = self.line_ids.filtered(lambda l: l.to_process and l.qty_to_consolidate > 0)
        
        if not selected_lines:
            raise UserError("Selecciona al menos una línea.")

        picking_type = self.warehouse_id.out_type_id
        origin_names = ', '.join(set(selected_lines.mapped('order_id.name')))
        sale_orders = selected_lines.mapped('order_id')

        picking_vals = {
            'origin': origin_names,
            'partner_id': self.partner_id.id,
            'picking_type_id': picking_type.id,
            'location_id': picking_type.default_location_src_id.id,
            'location_dest_id': self.partner_id.property_stock_customer.id,
            'sale_order_ids': [(6, 0, sale_orders.ids)],
        }
        new_picking = self.env['stock.picking'].create(picking_vals)

        # Obtenemos la lista de campos válidos del modelo stock.move una sola vez
        valid_move_fields = self.env['stock.move']._fields.keys()

        moves_list = []
        for line in selected_lines:
            
            # --- 1. PREPARACIÓN DEL GRUPO (Si aplica) ---
            group_id = False
            if hasattr(line.order_id, 'procurement_group_id'):
                if not line.order_id.procurement_group_id:
                    try:
                        line.order_id.procurement_group_id = self.env['procurement.group'].create({
                            'name': line.order_id.name,
                            'move_type': 'direct',
                            'sale_id': line.order_id.id,
                            'partner_id': line.order_id.partner_shipping_id.id,
                        })
                    except Exception:
                        pass 
                if line.order_id.procurement_group_id:
                    group_id = line.order_id.procurement_group_id.id
            
            # --- 2. DICCIONARIO MÍNIMO VIABLE ---
            # Estos campos son el núcleo duro, deberían existir siempre.
            move_vals = {
                'product_id': line.product_id.id,
                'product_uom_qty': line.qty_to_consolidate,
                'product_uom': line.product_uom_id.id,
                'picking_id': new_picking.id,
                'location_id': new_picking.location_id.id,
                'location_dest_id': new_picking.location_dest_id.id,
                'sale_line_id': line.sale_line_id.id,
                'picking_type_id': picking_type.id,
                'warehouse_id': self.warehouse_id.id,
                'origin': line.order_id.name,
            }

            # --- 3. INYECCIÓN SEGURA DE CAMPOS "PELIGROSOS" ---
            # Verificamos uno a uno si el campo existe en el modelo antes de añadirlo.
            
            # Campo 'name' (Descripción)
            if 'name' in valid_move_fields:
                move_vals['name'] = line.product_id.name
            
            # Campo 'description_picking'
            if 'description_picking' in valid_move_fields:
                move_vals['description_picking'] = line.order_id.name
                
            # Campo 'group_id'
            if group_id and 'group_id' in valid_move_fields:
                move_vals['group_id'] = group_id

            moves_list.append(move_vals)
            
        self.env['stock.move'].create(moves_list)
        new_picking.action_confirm()
        new_picking.action_assign()

        msg = f"Consolidación creada: <a href='#' data-oe-model='stock.picking' data-oe-id='{new_picking.id}'>{new_picking.name}</a>"
        for order in sale_orders:
            order.message_post(body=msg)

        return {
            'type': 'ir.actions.act_window', 'res_model': 'stock.picking',
            'res_id': new_picking.id, 'view_mode': 'form', 'target': 'current',
        }

class ConsolidationWizardLine(models.TransientModel):
    _name = 'sale.order.consolidation.line'
    _description = 'Línea de Consolidación'

    wizard_id = fields.Many2one('sale.order.consolidation.wizard')
    to_process = fields.Boolean(string="Sel.", default=False) 
    
    order_id = fields.Many2one('sale.order', string="Pedido Origen")
    sale_line_id = fields.Many2one('sale.order.line')
    
    line_number = fields.Integer(
        related='sale_line_id.line_number', 
        string="#", 
        readonly=True
    )

    product_id = fields.Many2one('product.product', string="Producto")
    product_uom_id = fields.Many2one('uom.uom', string="UdM")
    qty_demand = fields.Float(string="Demanda")
    qty_already_delivered = fields.Float(string="Entregado")
    qty_to_consolidate = fields.Float(string="A Enviar")