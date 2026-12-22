# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class ProjectTask(models.Model):
    _inherit = 'project.task'

    # Campo 1: Horas Compradas (obtenidas de la línea de venta)
    horas_compradas_so = fields.Float(
        # --- AQUÍ ESTÁ EL CAMBIO ---
        string="Tiempo Pedido de Venta", # Antes decía "Horas Compradas (SO)"
        # ---------------------------
        related="sale_line_id.product_uom_qty",
        readonly=True,
        store=True, 
        help="Cantidad de horas compradas en la línea del pedido de venta asociada."
    )

    # Campo 2: Horas Restantes (Cálculo)
    horas_restantes_tarea = fields.Float(
        string="Horas Restantes en Tarea",
        compute='_compute_horas_restantes_tarea',
        store=False, 
        help="Horas Compradas - Tiempo Dedicado. Indica cuántas horas se pueden seguir imputando."
    )

    @api.depends('horas_compradas_so', 'effective_hours')
    def _compute_horas_restantes_tarea(self):
        for task in self:
            task.horas_restantes_tarea = task.horas_compradas_so - task.effective_hours

    # --- LA RESTRICCIÓN ---
    
    # La restricción se dispara cuando 'effective_hours' cambia.
    @api.constrains('effective_hours', 'sale_line_id')
    def _check_time_limit(self):
        for task in self:
            # Usamos el campo 'horas_compradas_so' que SÍ está almacenado
            if task.sale_line_id and task.horas_compradas_so > 0:
                
                # Comparamos el tiempo dedicado con las horas compradas
                # Añadimos una tolerancia de 0.01 por si hay decimales en los floats
                if task.effective_hours > (task.horas_compradas_so + 0.01):
                    raise ValidationError(
                        f"¡Límite de tiempo excedido para la Tarea: {task.name}! \n\n"
                        f"Esta tarea está limitada a {task.horas_compradas_so} horas (compradas en el pedido {task.sale_line_id.order_id.name}).\n"
                        f"El tiempo total imputado ({task.effective_hours}h) no puede exceder este límite."
                    )