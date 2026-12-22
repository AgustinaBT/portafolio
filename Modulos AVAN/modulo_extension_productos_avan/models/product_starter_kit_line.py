from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ProductStarterKitLine(models.Model):
    _name = 'product.starter.kit.line'
    _description = 'Componente del Kit de Inicio'
    _order = 'id'

    product_tmpl_id = fields.Many2one(
        'product.template',
        string='Plantilla de Producto',
        ondelete='cascade',
        required=True,
        index=True
    )
    
    product_id = fields.Many2one(
        'product.product',
        string='Producto Componente',
        required=True,
        domain="[('sale_ok', '=', True)]",
        help='Seleccione el producto que forma parte de este kit de inicio.'
    )
    
    quantity = fields.Float(
        string='Cantidad',
        default=1.0,
        required=True,
        help='Cantidad de este componente incluida en el kit de inicio.'
    )

    @api.constrains('product_tmpl_id', 'product_id')
    def _check_recursion(self):
        for line in self:
            # Prevent direct self-inclusion
            if line.product_id.product_tmpl_id == line.product_tmpl_id:
                raise ValidationError(
                    "Error de validación: No puedes agregar el producto '%s' como componente de su propio kit de inicio."
                    % line.product_id.display_name
                )
            
            # Prevent indirect/nested recursion:
            # If the component product itself is a starter kit, check that it doesn't eventually contain the parent template.
            # To be safe and simple, let's trace the sub-kits.
            visited = {line.product_tmpl_id.id}
            
            def check_kit(template):
                for sub_line in template.starter_kit_line_ids:
                    sub_tmpl = sub_line.product_id.product_tmpl_id
                    if sub_tmpl.id in visited:
                        raise ValidationError(
                            "Error de validación: Detectada una referencia circular en los kits de inicio con el producto '%s'."
                            % sub_line.product_id.display_name
                        )
                    if sub_tmpl.is_starter_kit:
                        visited.add(sub_tmpl.id)
                        check_kit(sub_tmpl)
                        visited.remove(sub_tmpl.id)
            
            if line.product_id.product_tmpl_id.is_starter_kit:
                check_kit(line.product_id.product_tmpl_id)
