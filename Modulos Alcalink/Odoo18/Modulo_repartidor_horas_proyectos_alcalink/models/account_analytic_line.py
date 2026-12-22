# -*- coding: utf-8 -*-
from odoo import models, fields

class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    # CAMBIO: De Many2one a una tarea, a Many2many a proyectos.
    target_project_ids = fields.Many2many(
        'project.project',
        'account_analytic_line_project_rel', # Tabla intermedia para la relación
        'line_id', 
        'project_id',
        string='Proyectos de Destino',
        help='Selecciona uno o más proyectos a los cuales se imputará este tiempo. El total de horas se dividirá entre los proyectos elegidos.',
        # El dominio se aplicará también en la vista para una mejor experiencia.
        domain="[('allow_timesheets', '=', True), ('company_id', '=', company_id)]"
    )