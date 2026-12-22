# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductProduct(models.Model):
    _inherit = 'product.product'

    # --- 11º/ CANTIDAD MÍNIMA (VARIANTE) ---
    min_order_quantity = fields.Integer(string="Cantidad mínima de pedido", default=1)

    # --- CAMPO PARA LA GALERÍA DE IMÁGENES ---
    selected_image_ids = fields.One2many(
        comodel_name='product.variant.image',
        inverse_name='product_id',
        string='Imágenes seleccionadas',
    )