# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError

class AccountAnalyticLine(models.Model):
    _inherit = 'account.analytic.line'

    @api.constrains('name', 'project_id')
    def _check_name_length(self):
        """
        Valida que la descripción del parte de horas tenga al menos 10 caracteres.
        Esta validación se aplica únicamente a las líneas de horas (partes de horas)
        que están asociadas a un proyecto.
        """
        for line in self:
            # Solo aplicamos la restricción si la línea está vinculada a un proyecto
            if line.project_id:
                # Usamos .strip() para eliminar espacios en blanco al inicio o final
                if not line.name or len(line.name.strip()) < 10:
                    raise ValidationError("La descripción del parte de horas debe tener al menos 10 caracteres.")