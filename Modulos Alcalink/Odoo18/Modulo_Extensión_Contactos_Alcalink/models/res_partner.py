# models.py
from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'

      # Método para redirigir a la vista de proyectos relacionados
    def action_view_related_projects(self):
        self.ensure_one()
        return {
            'name': 'Proyectos Relacionados',
            'type': 'ir.actions.act_window',
            'res_model': 'project.project',
            'view_mode': 'tree,form',
            'views': [(False, 'list'), (False, 'form')],
            'domain': [('partner_id', '=', self.id)],
            'context': dict(self.env.context, default_partner_id=self.id),
        }  

   
    cms = fields.Char(string='CMS', help="CMS utilizado para el sitio web.")
    control_alcalink = fields.Char(string='Acceso CRM Antiguo', help="CMS utilizado para el sitio web.")
    cms_version = fields.Char(string='Versión del CMS', help="Versión del CMS utilizado.")
    number_of_orders = fields.Integer(string='Número de Pedidos', help="Número de pedidos realizados en el sitio.")


     # Campos para redes sociales (checkbox)
    instagram = fields.Boolean(string='Instagram')
    facebook = fields.Boolean(string='Facebook')
    tiktok = fields.Boolean(string='TikTok')
    linkedin = fields.Boolean(string='LinkedIn')
    youtube = fields.Boolean(string='YouTube')


    # Nuevos campos
    number_of_employees = fields.Integer(string="Número de Empleados")
    annual_turnover = fields.Float(string="Facturación Anual (Last Year)", default=0.0, digits=(16, 2))
    industry_type = fields.Selection([
        ('alimentario', 'Alimentario'),
        ('construccion', 'Construcción'),
        ('servicios', 'Servicios'),
        ('informatica_electronica', 'Informática y Electrónica'),
        ('transporte', 'Transporte'),
        ('otros', 'Otros')
    ], string="Sector de la Empresa", default=False)
    
    # Cambiar la referencia al campo de moneda usando la moneda de la empresa
    annual_sales = fields.Monetary(
        string='Ventas Anuales', 
        currency_field='currency_id', 
        help="Ventas anuales en euros."
    )
    average_ticket = fields.Monetary(
        string='Ticket Medio', 
        currency_field='currency_id', 
        help="Ticket medio en euros."
    )
    
    # Usar currency_id de la empresa como valor por defecto
    currency_id = fields.Many2one(
        'res.currency', 
        related='company_id.currency_id', 
        readonly=True,
        help="Moneda asociada al contacto a través de la empresa."
    )


    # Campos de facturación y ventas
    annual_turnover = fields.Monetary(
        string="Facturación Anual (Last Year)", 
        currency_field='currency_id', 
        default=0.0,  # Valor predeterminado de 0.0
        help="Facturación anual del año anterior."
    )

    # Referencia a la moneda asociada a la empresa
    currency_id = fields.Many2one(
        'res.currency', 
        related='company_id.currency_id', 
        readonly=True,
        help="Moneda asociada al contacto a través de la empresa."
    )

