from odoo import models, fields

class CrmLead(models.Model):
    _inherit = 'crm.lead'

    # Campos Legacy (Texto y Fechas)
    k_opportunity3 = fields.Char(
        string='K_OPPORTUNITY3',
        help="Campo de texto migrado de sistema legacy"
    )
    d_change3 = fields.Datetime(
        string='D_CHANGE3'
    )
    # Nota: Odoo ya tiene partner_id, pero si necesitas este campo específico de texto:
    k_company = fields.Char(
        string='K_COMPANY'
    )
    d_change2 = fields.Datetime(
        string='D_CHANGE2'
    )

    # Campos de Negocio
    rebate_percent = fields.Float(
        string='Rebaja %',
        digits=(16, 2)  # Muestra 2 decimales
    )
    reason_custom = fields.Char(
        string='Razón'
    )
    margin_percent = fields.Float(
        string='Margen %',
        digits=(16, 2)
    )
    
    # Fechas
    date_offer = fields.Date(string='Fecha de oferta')
    date_negotiation = fields.Date(string='Fecha de negociación')
    
    # "Fecha de finalización": Usamos un custom para no chocar con 'date_deadline' (Cierre previsto)
    date_finished_legacy = fields.Date(string='Fecha de finalización')
    
    # "Estado cambiado el": Custom para que Odoo no lo sobrescriba al importar
    date_state_changed_legacy = fields.Datetime(string='Estado cambiado el')
    
    # "Utilizado el"
    used_at = fields.Datetime(string='Utilizado el')

    # Textos varios
    invoice_config = fields.Char(string='Configuración de las facturas')
    competitors_text = fields.Char(string='Competidores') # Odoo usa tags, aquí texto simple
    owner_key = fields.Char(string='Clave del propietario')
    ad_content = fields.Char(string='Anuncio')
    reference_legacy = fields.Char(string='Referencia')

    # Importe (Texto con moneda Euro según solicitud)
    # Nota: Lo ideal en Odoo es Monetary, pero si pides Texto, usamos Char.
    amount_eur_text = fields.Char(
        string='Importe (Texto/EUR)', 
        help="Ejemplo: 1500.00 EUR"
    )

    # Vendedor -> Usaremos 'user_id' en la vista
    # Descripción -> Usaremos 'description' en la vista

    # Lote 4: Última solicitud (Los que dieron "NO" en la auditoría)
    key_legacy = fields.Char(string='Clave')
    
    created_at_legacy = fields.Datetime(
        string='Creado el (Histórico)',
        help="Fecha original de creación en el sistema anterior (Legacy)."
    )
    
    amount_weighted_legacy = fields.Char(
        string='Importe ponderado (Texto)',
        help="Valor importado. Odoo calcula el suyo propio automáticamente."
    )
    
    amount_consolidated_legacy = fields.Char(string='Importe consol.')