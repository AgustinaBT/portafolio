from odoo import models, fields

class ProductMetaKeyword(models.Model):
    _name = 'product.meta.keyword'
    _description = 'Meta Palabras Clave para Productos'

    name = fields.Char(string='Nombre', required=True)
