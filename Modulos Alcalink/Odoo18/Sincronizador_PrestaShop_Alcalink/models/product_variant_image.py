# En models/product_variant_image.py

# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductVariantImage(models.Model):
    _name = 'product.variant.image'
    _description = 'Galería de Imágenes de Variante'
    _order = 'sequence, id'

    # name = fields.Char("Etiqueta")
    # image = fields.Image("Imagen", required=True)
    # sequence = fields.Integer(default=10, help="Define el orden de las imágenes.")

    # Esta relación apunta a la variante (product.product)
    # product_id = fields.Many2one(
    #     'product.product', 
    #     string='Variante de Producto', 
    #     ondelete='cascade',
    #     index=True,
    #     copy=False
    # )

    product_id = fields.Many2one('product.product', string='Variante', required=True, ondelete='cascade')
    image_id = fields.Many2one('product.image', string='Imagen', required=True)
    sequence = fields.Integer(string='Secuencia', default=10)

    # Campos relacionados para poder usarlos directamente en la vista
    image_name = fields.Char(related='image_id.name', string='Nombre', store=True)
    image_meta_title = fields.Char(related='image_id.meta_title', string='Meta título', store=True)
    image_file = fields.Image(related='image_id.image', string='Imagen', store=True)