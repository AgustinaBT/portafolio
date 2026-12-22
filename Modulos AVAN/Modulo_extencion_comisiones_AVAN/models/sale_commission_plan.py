from odoo import models, fields, api

class SaleCommissionPlan(models.Model):
    _inherit = 'sale.commission.plan'

    user_type = fields.Selection(
        selection_add=[
            ('distributor', 'Distribuidor'),
            ('tech_rep', 'Representante Técnico'),
        ],
        ondelete={'distributor': 'cascade', 'tech_rep': 'cascade'}
    )
    type = fields.Selection(
        selection_add=[
            ('distributor', 'Distribuidor'),
            ('tech_rep', 'Representante Técnico'),
        ],
        ondelete={'distributor': 'cascade', 'tech_rep': 'cascade'}
    )

    @api.onchange('type')
    def _onchange_type_sync_user_type(self):
        if self.type in ('distributor', 'tech_rep'):
            if getattr(self, 'user_type', False) != self.type:
                try:
                    self.user_type = self.type
                except Exception:
                    pass
        else:
            if getattr(self, 'user_type', False) in ('distributor', 'tech_rep'):
                try:
                    self.user_type = 'person'
                except Exception:
                    pass

    @api.onchange('user_type')
    def _onchange_user_type_sync_type(self):
        if self.user_type in ('distributor', 'tech_rep'):
            if getattr(self, 'type', False) != self.user_type:
                try:
                    self.type = self.user_type
                except Exception:
                    pass
        else:
            if getattr(self, 'type', False) in ('distributor', 'tech_rep'):
                self.type = False

    @api.onchange('user_type', 'type')
    def _onchange_type_filter_user_ids(self):
        plan_type = self.user_type if self.user_type in ('distributor', 'tech_rep') else (self.type if self.type in ('distributor', 'tech_rep') else False)
        if plan_type == 'distributor':
            domain = [('is_distributor', '=', True)]
        elif plan_type == 'tech_rep':
            domain = [('is_tech_rep', '=', True)]
        else:
            domain = []
        return {'domain': {'user_ids': domain}}





class SaleCommissionPlanUser(models.Model):
    _inherit = 'sale.commission.plan.user'

    partner_id = fields.Many2one(
        'res.partner',
        string='Distribuidor / Rep. Técnico'
    )
    is_distributor = fields.Boolean(
        related='partner_id.is_distributor',
        string='Es Distribuidor',
        readonly=True,
    )
    is_tech_rep = fields.Boolean(
        related='partner_id.is_tech_rep',
        string='Es Representante Técnico',
        readonly=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        shared_user = self._get_shared_user()
        for vals in vals_list:
            if 'partner_id' in vals and not vals.get('user_id'):
                vals['user_id'] = shared_user.id
        return super().create(vals_list)

    def write(self, vals):
        if 'partner_id' in vals and not vals.get('user_id'):
            vals['user_id'] = self._get_shared_user().id
        return super().write(vals)

    def _get_shared_user(self):
        login = 'external_commission_agent@avan.local'
        user = self.env['res.users'].sudo().with_context(active_test=False).search([('login', '=', login)], limit=1)
        if not user:
            portal_group = self.env.ref('base.group_portal', raise_if_not_found=False)
            group_ids = [(6, 0, [portal_group.id])] if portal_group else []
            partner = self.env['res.partner'].sudo().create({
                'name': 'Agente de Comisión Externo',
                'email': login,
            })
            user = self.env['res.users'].sudo().create({
                'name': 'Agente de Comisión Externo',
                'login': login,
                'partner_id': partner.id,
                'active': True,
                'group_ids': group_ids,
            })
        elif not user.active:
            user.write({'active': True})
        return user


class SaleCommissionPlanAchievement(models.Model):

    _inherit = 'sale.commission.plan.achievement'

    partner_id = fields.Many2one(
        'res.partner',
        string='Cliente',
        help='Filtrar logros únicamente para las ventas/facturas de este cliente.'
    )
    partner_ids = fields.Many2many(
        'res.partner',
        'sale_commission_plan_achievement_partner_rel',
        'achievement_id',
        'partner_id',
        string='Clientes',
        help='Filtrar logros únicamente para las ventas/facturas de estos clientes.'
    )
    partner_id_domain = fields.Binary(
        compute='_compute_partner_id_domain',
        exportable=False
    )

    @api.depends('plan_id', 'plan_id.user_ids', 'plan_id.user_ids.user_id', 'plan_id.user_ids.partner_id', 'plan_id.user_type', 'plan_id.type')
    def _compute_partner_id_domain(self):
        for rec in self:
            plan = rec.plan_id
            if not plan or not plan.user_ids:
                rec.partner_id_domain = []
                continue

            plan_type = plan.user_type if plan.user_type in ('distributor', 'tech_rep') else (plan.type if plan.type in ('distributor', 'tech_rep') else 'person')
            assigned_users = plan.user_ids.mapped('user_id')
            
            if plan_type in ('distributor', 'tech_rep'):
                assigned_partners = plan.user_ids.mapped('partner_id')
            else:
                assigned_partners = assigned_users.mapped('partner_id')

            if plan_type == 'distributor' and assigned_partners:
                rec.partner_id_domain = [('distributor_id', 'in', assigned_partners.ids)]
            elif plan_type == 'tech_rep' and assigned_partners:
                rec.partner_id_domain = [('tech_rep_id', 'in', assigned_partners.ids)]
            elif assigned_users:
                rec.partner_id_domain = [('user_id', 'in', assigned_users.ids)]
            else:
                rec.partner_id_domain = []

    def _match_partner(self, partner):
        """
        Verifica si una empresa/cliente coincide con el logro de comisión.
        """
        self.ensure_one()
        if not partner:
            return False
        if self.partner_id and partner != self.partner_id and partner.commercial_partner_id != self.partner_id:
            return False
        if self.partner_ids and partner not in self.partner_ids and partner.commercial_partner_id not in self.partner_ids:
            return False
        return True
