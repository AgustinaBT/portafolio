from odoo import models, fields

class StockPicking(models.Model):
    _inherit = 'stock.picking'

    expiration_date = fields.Date(
        string='Fecha de Vencimiento',
        help='Fecha de vencimiento de este remito / documento.'
    )
