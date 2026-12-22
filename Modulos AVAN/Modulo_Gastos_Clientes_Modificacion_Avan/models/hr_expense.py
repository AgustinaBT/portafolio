from odoo import models, fields, api, _
import logging

_logger = logging.getLogger(__name__)

class HrExpense(models.Model):
    _inherit = 'hr.expense'

    client_id = fields.Many2one(
        'res.partner',
        string='Cliente Asociado',
        help='Cliente al que se imputa el gasto/viático para control de costos. No genera refacturación.'
    )
    tag_ids = fields.Many2many(
        'hr.expense.tag',
        string='Etiquetas',
        help='Etiquetas para categorizar y filtrar gastos.'
    )
    breakdown_line_ids = fields.One2many(
        'hr.expense.breakdown.line',
        'expense_id',
        string='Desglose de Adicionales'
    )
    additional_amount_total = fields.Monetary(
        string='Total Adicionales',
        compute='_compute_additional_amount_total',
        store=True,
        currency_field='currency_id'
    )

    @api.depends('breakdown_line_ids.amount')
    def _compute_additional_amount_total(self):
        for record in self:
            record.additional_amount_total = sum(record.breakdown_line_ids.mapped('amount'))

    @api.depends('quantity', 'price_unit', 'tax_ids', 'breakdown_line_ids.amount', 'currency_id')
    def _compute_untaxed_amount_currency(self):
        super()._compute_untaxed_amount_currency()
        for record in self:
            if record.additional_amount_total and hasattr(record, 'untaxed_amount_currency'):
                record.untaxed_amount_currency = (record.untaxed_amount_currency or 0.0) + record.additional_amount_total

    @api.onchange('client_id')
    def _onchange_client_id_set_analytic(self):
        """
        Al seleccionar un cliente, busca o crea su cuenta analítica y la asigna 
        automáticamente a la Distribución Analítica al 100%.
        """
        for record in self:
            if not record.client_id:
                continue
            
            partner = record.client_id
            
            analytic_account = self.env['account.analytic.account'].search([
                ('partner_id', '=', partner.id)
            ], limit=1)
            
            if not analytic_account:
                analytic_account = self.env['account.analytic.account'].search([
                    ('name', '=', partner.name)
                ], limit=1)
                
                if analytic_account:
                    analytic_account.write({'partner_id': partner.id})
                else:
                    plan = self.env['account.analytic.plan'].search([], limit=1)
                    analytic_account = self.env['account.analytic.account'].create({
                        'name': partner.name,
                        'plan_id': plan.id if plan else False,
                        'partner_id': partner.id,
                    })

            if analytic_account:
                record.analytic_distribution = {
                    str(analytic_account.id): 100.0
                }

    def _create_moves(self):
        moves = super()._create_moves() if hasattr(super(), '_create_moves') else False
        if moves:
            moves._process_breakdown_lines()
        return moves

    def action_move_create(self):
        res = super().action_move_create() if hasattr(super(), 'action_move_create') else False
        moves = getattr(self, 'account_move_ids', False) or getattr(self, 'account_move_id', False)
        if moves:
            moves._process_breakdown_lines()
        return res
