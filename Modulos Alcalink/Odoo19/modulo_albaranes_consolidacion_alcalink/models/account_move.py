from odoo import models, fields, api

class AccountMove(models.Model):
    _inherit = 'account.move'

    # Campo de formato específico para factura
    invoice_format_id = fields.Many2one(
        'delivery.print.format', 
        string="Formato de Impresión",
        compute="_compute_invoice_format",
        store=True,
        readonly=False
    )

    @api.depends('partner_id')
    def _compute_invoice_format(self):
        for move in self:
            # Si es una factura de cliente (out_invoice/out_refund), traemos su preferencia
            if move.move_type in ('out_invoice', 'out_refund'):
                move.invoice_format_id = move.partner_id.invoice_format_id
            else:
                move.invoice_format_id = False