from odoo import models, fields

class DeliveryPrintFormat(models.Model):
    _name = 'delivery.print.format'
    _description = 'Formatos de Impresión'

    name = fields.Char(string="Nombre del Formato", required=True)
    
    # Eje 1: Económico
    price_type = fields.Selection([
        ('valued', 'Valorado (Con Precios)'),
        ('non_valued', 'Sin Valorar (Solo Cantidades)')
    ], string="Información Económica", default='valued', required=True) # Default valued para facturas

    # Eje 2: Diseño
    layout_type = fields.Selection([
        ('mail', 'Para Mail (Diseño Estándar con Logo)'),
        ('pre_printed', 'Papel Pre-impreso (Sin Cabecera/Pie)')
    ], string="Diseño de Página", default='mail', required=True)
    
class ResPartner(models.Model):
    _inherit = 'res.partner'
    
    # Preferencias separadas
    delivery_format_id = fields.Many2one('delivery.print.format', string="Formato de Albarán")
    invoice_format_id = fields.Many2one('delivery.print.format', string="Formato de Factura") 