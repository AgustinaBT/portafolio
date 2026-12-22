from odoo import models, fields, api
from odoo.tools import html2plaintext

class ProjectTask(models.Model):
    _inherit = 'project.task'

    # --- CAMPOS OBLIGATORIOS ---
    partner_id = fields.Many2one(required=True)
    allocated_hours = fields.Float(string="Horas Asignadas",  required=True)
    
    # ===== CORRECCIÓN AQUÍ =====
    # Changed fields.Date to fields.Datetime for compatibility with Odoo Enterprise
    date_deadline = fields.Datetime(string="Fecha Límite", required=True)
    
    user_ids = fields.Many2many(required=True)

    # --- CAMPO DE DESCRIPCIÓN INTERNA (sin cambios) ---
    descripcion_interna = fields.Html(string='Descripción interna', sanitize=False, strip_style=False)

    # --- NUEVO CAMPO PARA RESUMEN (sin cambios) ---
    descripcion_resumida = fields.Text(
        string="Resumen de Descripción",
        compute='_compute_descripcion_resumida',
        store=True,
        help="Un resumen de los primeros 150 caracteres de la descripción interna."
    )

    @api.depends('descripcion_interna')
    def _compute_descripcion_resumida(self):
        """
        Calcula el resumen a partir del campo HTML 'descripcion_interna'.
        Convierte el HTML a texto plano y lo trunca.
        """
        for task in self:
            if task.descripcion_interna:
                plain_text = html2plaintext(task.descripcion_interna).strip()
                if len(plain_text) > 150:
                    task.descripcion_resumida = plain_text[:150] + "..."
                else:
                    task.descripcion_resumida = plain_text
            else:
                task.descripcion_resumida = False