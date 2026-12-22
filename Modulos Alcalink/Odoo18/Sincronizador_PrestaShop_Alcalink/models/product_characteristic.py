# -*- coding: utf-8 -*-
from odoo import models, fields

class ProductFeature(models.Model):
    """
    Define el "Nombre" de la característica.
    Ej: "Composición", "Material", "Peso", "RAM".
    """
    _name = 'product.feature'
    _description = 'Característica de Producto (Nombre)'
    _order = 'sequence, name'

    name = fields.Char(string='Nombre de Característica', required=True, translate=True)
    sequence = fields.Integer(string='Secuencia', default=1)
    value_ids = fields.One2many(
        comodel_name='product.feature.value',
        inverse_name='feature_id',
        string='Valores Posibles'
    )

class ProductFeatureValue(models.Model):
    """
    Define los "Valores" predefinidos para una característica.
    Ej: "Algodón", "Poliéster", "16GB".
    """
    _name = 'product.feature.value'
    _description = 'Valor de Característica de Producto'
    _order = 'sequence, name'

    name = fields.Char(string='Valor', required=True, translate=True)
    sequence = fields.Integer(string='Secuencia', default=1)
    feature_id = fields.Many2one(
        comodel_name='product.feature',
        string='Característica',
        required=True,
        ondelete='cascade'
    )

class ProductTemplateFeatureLine(models.Model):
    """
    Esta es la línea que une al Producto con la Característica y su Valor.
    Ej: [Camiseta XYZ] -> [Composición] -> [Algodón]
    """
    _name = 'product.template.feature.line'
    _description = 'Línea de Característica en Plantilla de Producto'
    _order = 'sequence, id'

    product_tmpl_id = fields.Many2one(
        comodel_name='product.template',
        string='Plantilla de Producto',
        required=True,
        ondelete='cascade'
    )
    feature_id = fields.Many2one(
        comodel_name='product.feature',
        string='Característica',
        required=True,
        ondelete='cascade'
    )
    value_id = fields.Many2one(
        comodel_name='product.feature.value',
        string='Valor',
        required=True,
        ondelete='cascade',
        # Este domain es clave: solo muestra valores de la característica seleccionada
        domain="[('feature_id', '=', feature_id)]" 
    )
    sequence = fields.Integer(string='Secuencia', default=1)