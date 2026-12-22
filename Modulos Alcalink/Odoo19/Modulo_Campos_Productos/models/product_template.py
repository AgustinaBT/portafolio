from odoo import models, fields, api

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    # Definición de campos técnicos
    weight_gram = fields.Float(
        string="Peso (gr)",
        help="Peso del producto en gramos."
    )
    mandrel_weight = fields.Float(
        string="Peso Mandril (gr)",
        help="Peso del mandril en gramos."
    )
    outer_diameter = fields.Float(
        string="Diámetro Externo (mm)",
        help="Diámetro externo en milímetros."
    )
    thickness_microns = fields.Float(
        string="Espesor (micras)",
        help="Espesor en micras."
    )
    scrap_cost = fields.Float(
        string="Scrap (€/KG)",
        digits='Product Price',
        help="Costo del scrap por kilogramo."
    )