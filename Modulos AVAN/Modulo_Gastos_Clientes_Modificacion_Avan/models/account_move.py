from odoo import models, api, fields
import logging

_logger = logging.getLogger(__name__)

class AccountMove(models.Model):
    _inherit = 'account.move'

    @api.model_create_multi
    def create(self, vals_list):
        moves = super().create(vals_list)
        moves._process_breakdown_lines()
        return moves

    def write(self, vals):
        res = super().write(vals)
        if any(k in vals for k in ('line_ids', 'invoice_line_ids', 'state', 'partner_id')):
            self._process_breakdown_lines()
        return res

    def _process_breakdown_lines(self):
        for move in self:
            if move.state == 'posted':
                continue

            expenses = False
            if hasattr(move.line_ids, 'expense_id'):
                expenses = move.line_ids.mapped('expense_id')
            if not expenses and getattr(move, 'expense_id', False):
                expenses = move.expense_id
            if not expenses and hasattr(move, 'expense_sheet_id') and move.expense_sheet_id:
                expenses = move.expense_sheet_id.expense_line_ids
            if not expenses:
                expenses = self.env['hr.expense'].search([('account_move_id', '=', move.id)])

            if not expenses:
                continue

            for expense in expenses:
                if not expense.breakdown_line_ids:
                    continue

                # Determinar la cuenta contable de gasto por defecto de la categoría o producto
                account_id = (
                    expense.account_id 
                    or expense.product_id.property_account_expense_id 
                    or expense.product_id.categ_id.property_account_expense_categ_id
                )

                if not account_id:
                    base_lines = move.line_ids.filtered(lambda l: (l.debit > 0 or l.price_unit > 0) and l.account_id)
                    if base_lines:
                        account_id = base_lines[0].account_id

                if not account_id:
                    continue

                lines_to_create = []
                for line in expense.breakdown_line_ids:
                    if line.amount <= 0:
                        continue

                    concept_name = line.concept_id.name if line.concept_id else 'Adicional'
                    label = f"{concept_name} - {line.description}" if line.description else concept_name

                    existing = move.line_ids.filtered(lambda l: l.name == label)
                    if existing:
                        continue

                    line_val = {
                        'move_id': move.id,
                        'name': label,
                        'account_id': account_id.id,
                        'quantity': 1.0,
                        'price_unit': line.amount,
                        'partner_id': expense.client_id.id or move.partner_id.id,
                        'analytic_distribution': expense.analytic_distribution or False,
                    }
                    if move.is_invoice(include_receipts=True):
                        line_val['display_type'] = 'product'

                    lines_to_create.append(line_val)

                if lines_to_create:
                    try:
                        self.env['account.move.line'].create(lines_to_create)
                    except Exception as e:
                        _logger.warning("No se pudieron crear las líneas de desglose en el asiento: %s", e)
