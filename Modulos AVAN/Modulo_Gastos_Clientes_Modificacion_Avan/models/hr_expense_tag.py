from odoo import models, fields

class HrExpenseTag(models.Model):
    _name = 'hr.expense.tag'
    _description = 'Etiqueta de Gasto'
    _order = 'name'

    name = fields.Char(string='Nombre de Etiqueta', required=True, translate=True)
    color = fields.Integer(string='Color')
    active = fields.Boolean(string='Activo', default=True)
