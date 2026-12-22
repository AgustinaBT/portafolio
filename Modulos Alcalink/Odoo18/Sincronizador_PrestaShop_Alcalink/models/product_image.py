# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductImage(models.Model):
    _name = 'product.image'
    _description = 'Product Image Gallery'
    _order = 'sequence, id'

    name = fields.Char("Etiqueta")
    image = fields.Image("Imagen", required=True)
    sequence = fields.Integer(default=10, help="Define el orden de las imágenes.")
    
    # --- Relación con el producto ---
    product_tmpl_id = fields.Many2one(
        'product.template', 
        string='Producto', 
        ondelete='cascade', # Si se borra el producto, se borran sus imágenes
        index=True,
        copy=False
    )
    #cambios paco: se añade campo meta título a las imágenes
    # --- 19º/ META TÍTULO PARA IMÁGENES ---
    meta_title = fields.Char(string="Meta Título")