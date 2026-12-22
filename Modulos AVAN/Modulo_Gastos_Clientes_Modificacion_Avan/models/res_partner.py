from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'

    expense_count = fields.Integer(
        string='Cantidad de Gastos',
        compute='_compute_expense_count'
    )

    def _compute_expense_count(self):
        for partner in self:
            partner.expense_count = self.env['hr.expense'].search_count([
                ('client_id', '=', partner.id)
            ])

    def action_view_partner_expenses(self):
        self.ensure_one()
        action = self.env["ir.actions.actions"]._for_xml_id("hr_expense.hr_expense_actions_all")
        # Filtrar gastos donde el cliente asociado sea este contacto o sus contactos hijos
        partner_ids = [self.id] + self.child_ids.ids
        action['domain'] = [('client_id', 'in', partner_ids)]
        action['context'] = {'default_client_id': self.id}
        action['name'] = f"Gastos de {self.name}"
        return action
