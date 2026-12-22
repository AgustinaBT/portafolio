from odoo import models, fields, api

class HrExpenseBreakdownConcept(models.Model):
    _name = 'hr.expense.breakdown.concept'
    _description = 'Concepto de Adicional / Viático'
    _order = 'name'

    name = fields.Char(string='Nombre del Concepto', required=True)
    code = fields.Char(string='Código')
    active = fields.Boolean(string='Activo', default=True)


class HrExpenseBreakdownLine(models.Model):
    _name = 'hr.expense.breakdown.line'
    _description = 'Línea de Desglose Adicional de Gasto'

    expense_id = fields.Many2one(
        'hr.expense',
        string='Gasto',
        required=True,
        ondelete='cascade'
    )
    currency_id = fields.Many2one(
        related='expense_id.currency_id',
        string='Moneda',
        readonly=True
    )
    concept_id = fields.Many2one(
        'hr.expense.breakdown.concept',
        string='Concepto',
        required=True
    )
    description = fields.Char(
        string='Descripción / Notas'
    )
    amount = fields.Monetary(
        string='Importe',
        currency_field='currency_id',
        required=True,
        default=0.0
    )
