from odoo import models, fields, api, _
from odoo.exceptions import UserError

class AvanDespachoWizard(models.TransientModel):
    _name = 'avan.comodato.despacho.wizard'
    _description = 'Asistente de Entregas Parciales a Demanda'

    comodato_id = fields.Many2one('avan.comodato', string='Comodato Origen', readonly=True)
    partner_id = fields.Many2one('res.partner', related='comodato_id.partner_id', string='Cliente')
    
    # Por defecto, seleccionamos el almacén principal de la compañía
    warehouse_id = fields.Many2one(
        'stock.warehouse', 
        string='Almacén de Salida', 
        required=True,
        default=lambda self: self.env['stock.warehouse'].search([('company_id', '=', self.env.company.id)], limit=1)
    )
    
    line_ids = fields.One2many('avan.comodato.despacho.line', 'wizard_id', string='Líneas a Despachar')

    def action_create_picking(self):
        """
        Método central que lee las cantidades ingresadas por el usuario, 
        valida los saldos y genera el Remito (stock.picking) de salida.
        """
        self.ensure_one()
        
        # 1. Filtramos solo los insumos que el usuario marcó para enviar hoy (cantidad > 0)
        lines_to_deliver = self.line_ids.filtered(lambda l: l.qty_to_deliver > 0)
        if not lines_to_deliver:
            raise UserError(_("Debes ingresar una cantidad mayor a 0 en al menos un insumo para generar el remito."))

        # 2. Buscamos el tipo de operación para "Órdenes de Entrega" (salida) del almacén seleccionado
        picking_type = self.env['stock.picking.type'].search([
            ('warehouse_id', '=', self.warehouse_id.id),
            ('code', '=', 'outgoing')
        ], limit=1)

        if not picking_type:
            raise UserError(_("No se encontró un tipo de operación de salida (Delivery Orders) configurado para el almacén seleccionado."))

        # 3. Preparamos la cabecera del Remito
        picking_vals = {
            'partner_id': self.partner_id.id,
            'picking_type_id': picking_type.id,
            'location_id': picking_type.default_location_src_id.id,
            'location_dest_id': self.partner_id.property_stock_customer.id,
            'origin': self.comodato_id.name,
            'comodato_id': self.comodato_id.id,  # Vínculo directo con nuestro contrato de comodato
        }
        picking = self.env['stock.picking'].create(picking_vals)

        # 4. Creamos los movimientos de inventario (stock.move) para cada insumo a despachar
        moves_list = []
        for line in lines_to_deliver:
            # Validación de seguridad: evitar despachar más de lo permitido en la canasta (evitar excedentes involuntarios)
            if line.qty_to_deliver > line.qty_pending:
                raise UserError(_("No puedes despachar más cantidad de la pendiente para el producto '%s'.") % line.product_id.display_name)

            moves_list.append({
                'name': line.product_id.name,
                'product_id': line.product_id.id,
                'product_uom_qty': line.qty_to_deliver,
                'product_uom': line.product_id.uom_id.id,
                'picking_id': picking.id,
                'location_id': picking.location_id.id,
                'location_dest_id': picking.location_dest_id.id,
                'comodato_line_id': line.comodato_line_id.id, # Enlace a nivel línea para descontar stock luego
            })
            
        self.env['stock.move'].create(moves_list)

        # 5. Confirmamos el remito para que Odoo reserve el stock y quede listo para Depósito
        picking.action_confirm()
        picking.action_assign()

        # 6. Dejamos un registro en el historial (Chatter) del Comodato para visibilidad de los comerciales
        mensaje = _("📦 Remito parcial generado desde el asistente: <a href='#' data-oe-model='stock.picking' data-oe-id='%s'>%s</a>") % (picking.id, picking.name)
        self.comodato_id.message_post(body=mensaje)

        # 7. Redirigimos la pantalla del usuario para que vea el Remito recién creado
        return {
            'name': _('Remito de Comodato Generado'),
            'type': 'ir.actions.act_window',
            'res_model': 'stock.picking',
            'res_id': picking.id,
            'view_mode': 'form',
            'target': 'current',
        }


class AvanDespachoWizardLine(models.TransientModel):
    _name = 'avan.comodato.despacho.line'
    _description = 'Línea del Asistente de Despacho'

    wizard_id = fields.Many2one('avan.comodato.despacho.wizard', string='Wizard')
    comodato_line_id = fields.Many2one('avan.comodato.line', string='Línea de Origen', required=True)
    
    # Campos de solo lectura traídos desde el contrato para informar al usuario
    product_id = fields.Many2one('product.product', related='comodato_line_id.product_id', string='Insumo / Producto', readonly=True)
    qty_pending = fields.Float(related='comodato_line_id.qty_pending', string='Saldo Pendiente', readonly=True)
    
    # El campo crítico donde Camila o Depósito ingresan cuánto van a sacar de la estantería HOY
    qty_to_deliver = fields.Float(string='A Despachar Hoy', default=0.0)