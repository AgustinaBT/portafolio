# models/project_task.py

from odoo import models, fields, _
from odoo.exceptions import UserError

class ProjectTask(models.Model):
    _inherit = 'project.task'

    def action_distribute_timesheets(self):
        """
        Procesa las líneas de tiempo que tienen proyectos de destino asignados.
        (Versión final con herencia de Sale Line ID)
        """
        self.ensure_one()

        AnalyticLine = self.env['account.analytic.line'].sudo()
        Task = self.env['project.task'].sudo()

        lines_to_process = self.timesheet_ids.filtered(lambda line: line.target_project_ids)

        if not lines_to_process:
            raise UserError(_("No hay partes de horas con 'Proyectos de Destino' para distribuir."))

        new_timesheet_vals_list = []
        destination_tasks_cache = {}

        for line in lines_to_process:
            target_projects = line.target_project_ids
            num_projects = len(target_projects)

            if num_projects == 0:
                continue

            divided_amount = line.unit_amount / num_projects

            for target_project in target_projects:
                if not target_project.account_id:
                    raise UserError(
                        _("El proyecto de destino '%s' no tiene una cuenta analítica asignada.") % (target_project.name)
                    )
                
                target_task = destination_tasks_cache.get(target_project.id)

                if not target_task:
                    target_task = Task.search([
                        ('name', '=', self.name),
                        ('project_id', '=', target_project.id)
                    ], limit=1)

                    if not target_task:
                        # --- MEJORA FINAL: Se añade la lógica para el 'sale_line_id' ---
                        # Preparamos los valores para la nueva tarea
                        new_task_vals = {
                            'name': self.name,
                            'project_id': target_project.id,
                            'timesheet_ids': [(5, 0, 0)], # Limpiamos las líneas de tiempo
                            # Si el proyecto de destino tiene un 'sale_line_id', lo asignamos.
                            # Si no, lo dejamos vacío (False).
                            'sale_line_id': target_project.sale_line_id.id if target_project.sale_line_id else False,
                        }
                        target_task = self.sudo().copy(new_task_vals)
                    
                    destination_tasks_cache[target_project.id] = target_task
                
                new_vals = {
                    'project_id': target_project.id,
                    'task_id': target_task.id,
                    'employee_id': line.employee_id.id,
                    'name': line.name,
                    'unit_amount': divided_amount,
                    'date': line.date,
                    'company_id': line.company_id.id,
                    'account_id': target_project.account_id.id,
                }
                new_timesheet_vals_list.append(new_vals)

        if new_timesheet_vals_list:
            AnalyticLine.create(new_timesheet_vals_list)
            lines_to_process.sudo().unlink()

            self.message_post(
                body=_("%d parte(s) de horas han sido distribuidos a %d nuevas líneas de tiempo.") % (len(lines_to_process), len(new_timesheet_vals_list))
            )

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Distribución Exitosa'),
                'message': _('Las horas han sido repartidas correctamente.'),
                'type': 'success',
                'next': {'type': 'ir.actions.client', 'tag': 'reload'},
            }
        }