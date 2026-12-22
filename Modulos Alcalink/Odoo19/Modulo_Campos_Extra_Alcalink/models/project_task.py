from odoo import models, fields

class ProjectTask(models.Model):
    _inherit = 'project.task'

    # --- Identificadores y Claves Legacy ---
    k_action4 = fields.Char(string='K_ACTION4')
    k_recurparent = fields.Char(string='K_RECURPARENT')
    k_company = fields.Char(string='K_COMPANY')
    key_legacy = fields.Char(string='Clave')
    owner_key = fields.Char(string='Clave del propietario')
    
    # --- Fechas y Tiempos ---
    d_change4 = fields.Datetime(string='D_CHANGE4')
    d_change3 = fields.Datetime(string='D_CHANGE3')
    d_change2 = fields.Datetime(string='D_CHANGE2')
    
    used_at = fields.Datetime(string='Utilizado el')
    modified_at_legacy = fields.Datetime(string='Modificado el')
    created_at_legacy = fields.Datetime(string='Creado el')
    
    date_start_legacy = fields.Datetime(string='Fecha de comienzo')
    date_end_legacy = fields.Datetime(string='Fecha de fin')
    date_due_legacy = fields.Date(string='Vencimiento') # Solicitado como Vencimiento (usualmente fecha)
    done_at_legacy = fields.Date(string='Hecho el')

    # --- Información de Negocio / Texto ---
    recurdef = fields.Char(string='RECURDEF')
    recurdef2 = fields.Char(string='RECURDEF2')
    
    subject_legacy = fields.Char(string='Asunto')
    company_legacy = fields.Char(string='Empresa') # Texto simple, no relación
    
    owner_legacy = fields.Char(string='Propietario') # Texto simple
    modified_by_legacy = fields.Char(string='Modificado por')
    fullusers = fields.Char(string='FULLUSERS')
    users_legacy = fields.Char(string='Usuarios')
    
    duration_text = fields.Char(string='Duración') # Texto según solicitud
    urgency_legacy = fields.Char(string='Urgencia')

    # --- Estados y Checks ---
    formatted_description = fields.Boolean(string='Descripción con formato')
    is_done_legacy = fields.Boolean(string='Hecho')