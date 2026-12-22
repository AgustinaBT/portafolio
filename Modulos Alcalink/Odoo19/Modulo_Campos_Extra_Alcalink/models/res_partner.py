# -*- coding: utf-8 -*-
from odoo import models, fields

class ResPartner(models.Model):
    _inherit = 'res.partner'

    # --- 1. CAMPOS INICIALES ---
    other_address = fields.Text(string="Otra dirección", help="Campo para dirección alternativa.")
    advertisement = fields.Text(string="Anuncio", help="Información de anuncios.")
    order_tranche = fields.Char(string="Tramo pedidos")
    presta_id = fields.Char(string="ID presta", help="ID vinculado a PrestaShop")
    total_euros_ordered = fields.Char(string="Total de euros pedidos")
    total_numbers_ordered = fields.Char(string="Total de números pedidos")
    
    shop_source = fields.Selection(
        selection=[
            ('custom_products', 'Productos Personalizados'),
            ('20mil', '20milproductos'),
            ('school_material', 'Material escolar'),
            ('20mil_me', '20Mil+ME')
        ],
        string="Tienda"
    )

    # --- 2. MÉTRICAS Y MARKETING ---
    last_order_date = fields.Date(string="Último pedido Fecha")
    interests_pp = fields.Boolean(string="Interesa PP")
    
    campaign_result = fields.Selection(
        selection=[
            ('unreachable', 'No localizable'),
            ('no_progress', 'No progresa'),
            ('positive', 'Positivo')
        ],
        string="Campaña resultado"
    )

    customer_start_date = fields.Date(string="Fecha alta cliente")
    new_buyer_id = fields.Char(string="ID nuevo comprador") # Corregido a Char
    
    new_account_purchase = fields.Selection(
        selection=[('yes', 'Si'), ('no', 'No')],
        string="Compra Nueva cuenta"
    )

    campaign_name = fields.Char(string="Campaña")
    
    categorization_status = fields.Selection(
        selection=[
            ('email', 'Email'),
            ('in_campaign', 'En campaña'),
            ('needs_campaign', 'Necesita campaña'),
            ('custom_products', 'Productos Personalizados'),
            ('no_interest', 'Sin interés'),
            ('alive', 'Vivo')
        ],
        string="Categorización"
    )

    # --- 3. NUEVOS CAMPOS (Lote Final) ---
    
    # Fecha y Hora
    used_at = fields.Datetime(string="Utilizado el")
    
    global_ranking = fields.Char(string="Ranking Global")
    employee_count_text = fields.Char(string="Número empleados") # Solicitado como Texto
    similar_name = fields.Char(string="Nombre se parece a")
    my_ranking = fields.Char(string="Mi ranking")
    
    catalog_sent = fields.Selection(
        selection=[('yes', 'Si'), ('no', 'No')],
        string="Enviado Catálogo"
    )
    
    cif_record = fields.Char(string="CIF")
    owner_key = fields.Char(string="Clave del propietario")
    
    # Checkbox
    formatted_description = fields.Boolean(string="Descripción con formato")
    
    record_key = fields.Char(string="Clave")
    record_owner = fields.Char(string="Propietario")

    # --- 4. TELEMARKETING ---
    # Usamos prefijo tm_ (telemarketing) para evitar conflictos con campos base (phone/email)
    tm_phone_1 = fields.Char(string="Teléfono 1")
    tm_phone_2 = fields.Char(string="Teléfono 2")
    tm_phone_3 = fields.Char(string="Teléfono 3")
    tm_phone_4 = fields.Char(string="Teléfono 4")
    
    tm_email_1 = fields.Char(string="Email 1")
    tm_email_2 = fields.Char(string="Email 2")
    tm_email_3 = fields.Char(string="Email 3")