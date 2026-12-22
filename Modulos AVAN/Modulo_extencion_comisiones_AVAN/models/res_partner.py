from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_distributor = fields.Boolean(
        string='Es Distribuidor',
        help='Marcar si este contacto actúa como Distribuidor.'
    )
    is_tech_rep = fields.Boolean(
        string='Es Representante Técnico',
        help='Marcar si este contacto actúa como Representante Técnico.'
    )
    distributor_id = fields.Many2one(
        'res.partner',
        string='Distribuidor',
        domain="[('is_distributor', '=', True)]",
        help='Distribuidor asociado a este cliente/empresa para el cálculo de comisiones.'
    )
    tech_rep_id = fields.Many2one(
        'res.partner',
        string='Representante Técnico',
        domain="[('is_tech_rep', '=', True)]",
        help='Representante Técnico asociado a este cliente/empresa para el cálculo de comisiones.'
    )
    assigned_partner_count = fields.Integer(
        string='Contactos Asignados',
        compute='_compute_assigned_partner_count'
    )




    def _compute_assigned_partner_count(self):
        for partner in self:
            domain = []
            user_ids = partner.user_ids.ids
            if user_ids:
                domain.append(('user_id', 'in', user_ids))
            if partner.is_distributor:
                domain.append(('distributor_id', '=', partner.id))
            if partner.is_tech_rep:
                domain.append(('tech_rep_id', '=', partner.id))

            if domain:
                if len(domain) > 1:
                    or_domain = ['|'] * (len(domain) - 1) + domain
                else:
                    or_domain = domain
                partner.assigned_partner_count = self.env['res.partner'].search_count(or_domain)
            else:
                partner.assigned_partner_count = 0

    def action_view_assigned_partners(self):
        self.ensure_one()
        domain = []
        user_ids = self.user_ids.ids
        if user_ids:
            domain.append(('user_id', 'in', user_ids))
        if self.is_distributor:
            domain.append(('distributor_id', '=', self.id))
        if self.is_tech_rep:
            domain.append(('tech_rep_id', '=', self.id))

        if len(domain) > 1:
            final_domain = ['|'] * (len(domain) - 1) + domain
        elif domain:
            final_domain = domain
        else:
            final_domain = [('id', '=', False)]

        return {
            'name': 'Contactos Asignados',
            'type': 'ir.actions.act_window',
            'res_model': 'res.partner',
            'view_mode': 'list,kanban,form',
            'domain': final_domain,
            'context': {
                'default_user_id': self.user_ids[0].id if self.user_ids else False,
            },
        }


class ResUsers(models.Model):
    _inherit = 'res.users'

    is_distributor = fields.Boolean(
        related='partner_id.is_distributor',
        string='Es Distribuidor',
        readonly=False,
        store=True,
    )
    is_tech_rep = fields.Boolean(
        related='partner_id.is_tech_rep',
        string='Es Representante Técnico',
        readonly=False,
        store=True,
    )

