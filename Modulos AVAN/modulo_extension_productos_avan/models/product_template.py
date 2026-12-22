from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    is_starter_kit = fields.Boolean(
        string='Kit de Inicio',
        help='Marcar si este producto es un kit de inicio y contiene componentes que se agregan automáticamente al pedido de venta.',
        default=False
    )
    
    starter_kit_line_ids = fields.One2many(
        'product.starter.kit.line',
        'product_tmpl_id',
        string='Líneas del Kit de Inicio',
        copy=True
    )
