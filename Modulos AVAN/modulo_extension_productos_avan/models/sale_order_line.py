from odoo import models, fields, api

class SaleOrderLine(models.Model):
    _inherit = 'sale.order.line'

    parent_line_id = fields.Many2one(
        'sale.order.line',
        string='Línea Principal del Kit',
        ondelete='cascade',
        index=True
    )
    
    child_line_ids = fields.One2many(
        'sale.order.line',
        'parent_line_id',
        string='Componentes del Kit'
    )
    
    is_starter_kit_line = fields.Boolean(
        string='Es componente de Kit',
        default=False
    )

    @api.depends('product_id', 'is_starter_kit_line')
    def _compute_price_unit(self):
        super(SaleOrderLine, self)._compute_price_unit()
        for line in self:
            if line.is_starter_kit_line:
                line.price_unit = 0.0

    @api.depends('product_id', 'is_starter_kit_line')
    def _compute_name(self):
        super(SaleOrderLine, self)._compute_name()
        for line in self:
            if line.is_starter_kit_line:
                prefix = "[Kit de Inicio] "
                if line.name and not line.name.startswith(prefix):
                    line.name = f"{prefix}{line.name}"

    @api.model_create_multi
    def create(self, vals_list):
        lines = super(SaleOrderLine, self).create(vals_list)
        
        # Filter for lines that are parent lines and have a starter kit defined, excluding comodato lines
        parents_to_process = lines.filtered(
            lambda l: not l.is_starter_kit_line 
            and not l.parent_line_id 
            and not (hasattr(l, 'is_comodato_line') and l.is_comodato_line)
            and l.product_id.product_tmpl_id.is_starter_kit
        )
        
        if parents_to_process:
            child_vals = []
            for line in parents_to_process:
                for kit_line in line.product_id.product_tmpl_id.starter_kit_line_ids:
                    qty = line.product_uom_qty * kit_line.quantity
                    child_vals.append({
                        'order_id': line.order_id.id,
                        'product_id': kit_line.product_id.id,
                        'product_uom_qty': qty,
                        'parent_line_id': line.id,
                        'is_starter_kit_line': True,
                        'price_unit': 0.0,
                    })
            if child_vals:
                self.create(child_vals)
                
        return lines

    def write(self, vals):
        res = super(SaleOrderLine, self).write(vals)
        
        # 1. Update child lines quantity if parent quantity changes
        if 'product_uom_qty' in vals:
            for line in self:
                if line.child_line_ids:
                    for child in line.child_line_ids:
                        kit_line = line.product_id.product_tmpl_id.starter_kit_line_ids.filtered(
                            lambda k: k.product_id == child.product_id
                        )
                        if kit_line:
                            child.write({'product_uom_qty': line.product_uom_qty * kit_line[0].quantity})
                            
        # 2. Re-create child lines if parent product changes
        if 'product_id' in vals:
            for line in self:
                if not line.is_starter_kit_line and not (hasattr(line, 'is_comodato_line') and line.is_comodato_line):
                    # Remove old children
                    if line.child_line_ids:
                        line.child_line_ids.unlink()
                    
                    # Create new children if the new product is a starter kit
                    if line.product_id.product_tmpl_id.is_starter_kit:
                        child_vals = []
                        for kit_line in line.product_id.product_tmpl_id.starter_kit_line_ids:
                            qty = line.product_uom_qty * kit_line.quantity
                            child_vals.append({
                                'order_id': line.order_id.id,
                                'product_id': kit_line.product_id.id,
                                'product_uom_qty': qty,
                                'parent_line_id': line.id,
                                'is_starter_kit_line': True,
                                'price_unit': 0.0,
                            })
                        if child_vals:
                            self.create(child_vals)
        return res

    def unlink(self):
        # Explicitly unlink child lines to ensure proper trigger of Odoo hooks
        children = self.mapped('child_line_ids')
        res = super(SaleOrderLine, self).unlink()
        if children:
            children.unlink()
        return res
