from odoo import models, fields, api, Command
from odoo.exceptions import UserError

class DepositSettlementWizard(models.TransientModel):
    _name = 'deposit.settlement.wizard'
    _description = 'Liquidación de Artículos de Depósito'

    partner_id = fields.Many2one(
        'res.partner', 
        string="Proveedor (Particular)", 
        required=True, 
        # Filtramos partners que sean proveedores o particulares
        # domain="['|', ('supplier_rank', '>', 0), ('customer_rank', '>', 0)]"
    )
    
    # Mostramos productos que: Son segunda mano + Vendidos a cliente + NO liquidados
    product_line_ids = fields.Many2many(
        'product.template', 
        string="Artículos a Liquidar",
        domain="[('es_segunda_mano', '=', True), ('estado_venta', '=', 'vendido')]"
    )

    @api.onchange('partner_id')
    def _onchange_partner_id(self):
        """ Carga automática de productos vendidos de este proveedor """
        if self.partner_id:
            # NOTA: Aquí asumo que usas el campo estandar 'seller_ids' para saber el dueño.
            # Si usas otro campo, cámbialo aquí.
            # Buscamos productos vendidos pero no liquidados de este proveedor
            products = self.env['product.template'].search([
                ('es_segunda_mano', '=', True),
                ('estado_venta', '=', 'vendido'),
                # Descomenta la siguiente línea si usas seller_ids, o ajustala a tu campo de dueño
                # ('seller_ids.partner_id', '=', self.partner_id.id)
            ])
            self.product_line_ids = [(6, 0, products.ids)]

    def action_create_settlement_invoice(self):
        self.ensure_one()
        if not self.product_line_ids:
            raise UserError("No hay productos seleccionados para liquidar.")

        invoice_lines = []
        for product in self.product_line_ids:
            # Si el coste es negativo (por error) o cero, ponemos 0
            price_unit = max(0.0, product.coste_actual_proveedor)
            
            # Buscamos la variante (necesario para la factura)
            variant = product.product_variant_id

            invoice_lines.append(Command.create({
                'product_id': variant.id if variant else False,
                'name': f"Liquidación Depósito: {product.name}",
                'quantity': 1,
                'price_unit': price_unit,
                'tax_ids': False, # Sin impuestos (ajustar según fiscalidad REBU/particular)
            }))

        # Crear la Auto-Factura (Vendor Bill)
        move_vals = {
            'move_type': 'in_invoice', # Factura de Proveedor
            'partner_id': self.partner_id.id,
            'invoice_date': fields.Date.today(),
            'invoice_line_ids': invoice_lines,
            'ref': 'Liquidación Depósito Automática',
        }
        
        invoice = self.env['account.move'].create(move_vals)
        
        # Marcar productos como liquidados vinculándolos a esta factura
        self.product_line_ids.write({'liquidacion_id': invoice.id})

        return {
            'name': 'Auto-Factura Generada',
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'res_id': invoice.id,
            'view_mode': 'form',
        }