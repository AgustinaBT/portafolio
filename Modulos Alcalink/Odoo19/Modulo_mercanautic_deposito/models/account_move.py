from odoo import models, fields

class AccountMove(models.Model):
    _inherit = 'account.move'

    def _post(self, soft=True):
        # Ejecutamos la lógica standard de posteo primero
        res = super()._post(soft)

        # Solo nos interesan las facturas de venta (out_invoice) publicadas
        for move in self.filtered(lambda m: m.move_type == 'out_invoice'):
            for line in move.invoice_line_ids:
                # Accedemos al template del producto
                prod = line.product_id.product_tmpl_id 
                
                if prod.es_segunda_mano:
                    vals = {
                        'factura_venta_id': move.id,
                    }
                    
                    # REGLA DEL DESCUENTO: Si la línea tiene >= 10% de descuento
                    # Nota: line.discount es un porcentaje (float)
                    if line.discount >= 10.0:
                        vals['penalizacion_venta'] = True
                    
                    prod.write(vals)
                    
                    # Forzamos recálculo inmediato del coste para que quede fijado
                    # con la fecha de esta factura
                    prod._cron_update_deposit_costs()
        
        return res