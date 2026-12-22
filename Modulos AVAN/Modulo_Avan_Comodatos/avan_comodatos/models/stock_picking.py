from odoo import models, fields

class StockMove(models.Model):
    _inherit = 'stock.move'

    # Campo puente a nivel de línea para saber qué línea del comodato descontar
    comodato_line_id = fields.Many2one('avan.comodato.line', string='Línea de Comodato Asociada', readonly=True)


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    # Campo puente a nivel de cabecera
    comodato_id = fields.Many2one('avan.comodato', string='Comodato Asociado', readonly=True)

    def button_validate(self):
        """
        Sobreescribimos el botón de validación nativo de Odoo.
        Cuando el remito pasa a estado 'Hecho', sumamos las cantidades a la canasta del comodato.
        """
        # 1. Ejecutamos el comportamiento estándar de Odoo
        res = super(StockPicking, self).button_validate()
        
        # 2. Inyectamos la regla de negocio de AVAN
        for picking in self:
            if picking.state == 'done' and picking.comodato_id:
                for move in picking.move_ids.filtered(lambda m: m.state == 'done' and m.comodato_line_id):
                    # Actualizamos la cantidad entregada sumando lo que efectivamente salió en este remito
                    move.comodato_line_id.qty_delivered += move.quantity
                    
        return res