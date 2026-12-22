# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.tools import date_utils

class Project(models.Model):
    _inherit = 'project.project'


    # --- NUEVO CAMPO DE IMAGEN AÑADIDO ---
    imagen_portada = fields.Image(
        string="Imagen de Portada",
        max_width=1920, max_height=1080,
        help="Imagen de portada para el proyecto, se mostrará en el formulario y en la vista kanban."
    )

    # --- CAMPO MODIFICADO ---
    # Este campo ahora se llama "Horas disponibles este mes" y es de tipo Float.
    # Se calcula con una nueva función: _compute_available_hours
    horas_disponibles_mes = fields.Float(
        string="Horas Disponibles este Mes",
        compute='_compute_available_hours',
        store=False,
        help="Calcula las horas que se pueden trabajar en base al monto facturado y el valor por hora. (Monto Facturado / Valor por Hora)"
    )

    # --- CAMPO EDITABLE ---
    valor_hora = fields.Float(
        string="Valor por Hora",
        default=60.0,
        tracking=True,
        help="Define el valor por hora de referencia para el proyecto. Los cambios se guardarán en el historial."
    )

    # --- CAMPOS CALCULADOS RESTANTES ---
    tiempo_imputado_mes = fields.Float(
        string="Tiempo Imputado este Mes",
        compute='_compute_project_timesheet_stats',
        store=False,
    )
    tiempo_imputado_tareas_mes = fields.Float(
        string="Tiempo Imputado a Tareas este Mes",
        compute='_compute_project_timesheet_stats',
        store=False,
    )
    monto_facturado_mes = fields.Monetary(
        string="Monto Facturado este Mes",
        compute='_compute_monthly_invoiced_amount',
        store=False,
    )

    # --- NUEVA FUNCIÓN DE CÁLCULO PARA HORAS DISPONIBLES (CORREGIDA)---
    @api.depends('monto_facturado_mes', 'valor_hora')
    def _compute_available_hours(self):
        for project in self:
            if project.valor_hora > 0:
                # Se realiza la división con los nombres de campo correctos
                project.horas_disponibles_mes = project.monto_facturado_mes / project.valor_hora
            else:
                # Si el valor por hora es 0, las horas disponibles también son 0
                project.horas_disponibles_mes = 0.0

    # --- MÉTODO DE TIMESHEETS (SIMPLIFICADO) ---
    @api.depends('tasks.timesheet_ids.unit_amount')
    def _compute_project_timesheet_stats(self):
        if not self:
            self.tiempo_imputado_mes = 0.0
            self.tiempo_imputado_tareas_mes = 0.0
            return
            
        today = fields.Date.context_today(self)
        start_of_month = date_utils.start_of(today, 'month')
        end_of_month = date_utils.end_of(today, 'month')
        
        timesheets_this_month = self.env['account.analytic.line'].search([
            ('project_id', 'in', self.ids),
            ('date', '>=', start_of_month),
            ('date', '<=', end_of_month)
        ])
        
        for project in self:
            project_timesheets = timesheets_this_month.filtered(lambda t: t.project_id == project)
            tiempo_imputado = sum(project_timesheets.mapped('unit_amount'))
            project.tiempo_imputado_mes = tiempo_imputado
            project.tiempo_imputado_tareas_mes = tiempo_imputado

   # --- MÉTODO DE FACTURACIÓN (MODIFICADO) ---
    def _compute_monthly_invoiced_amount(self):
        today = fields.Date.context_today(self)
        start_of_month = date_utils.start_of(today, 'month')
        end_of_month = date_utils.end_of(today, 'month')

        for project in self:
            invoices = self.env['account.move'].search([
                ('partner_id', '=', project.partner_id.id),
                ('invoice_date', '>=', start_of_month),
                ('invoice_date', '<=', end_of_month),
                ('state', '=', 'posted'),
                ('move_type', 'in', ['out_invoice', 'out_refund']),
            ])

            total_invoiced = sum(invoices.mapped('amount_untaxed'))
            project.monto_facturado_mes = total_invoiced



    horas_restantes = fields.Float(
        string="Horas Restantes",
        compute='_compute_horas_restantes',
        store=False,
        help="Resta: Horas Disponibles del Mes - Tiempo Imputado del Mes"
    )

    # --- FUNCIÓN DE CÁLCULO PARA EL NUEVO CAMPO ---
    # Depende de los dos campos que ya existen y funcionan.
    @api.depends('horas_disponibles_mes', 'tiempo_imputado_mes')
    def _compute_horas_restantes(self):
        for project in self:
            # Realiza la operación de resta que solicitaste.
            project.horas_restantes = project.horas_disponibles_mes - project.tiempo_imputado_mes