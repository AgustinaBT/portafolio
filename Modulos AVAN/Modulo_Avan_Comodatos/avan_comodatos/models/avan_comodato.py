from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class AvanComodato(models.Model):
    _name = 'avan.comodato'
    _description = 'Contrato de Comodato AVAN'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(string='Referencia', required=True, copy=False, readonly=True, default=lambda self: _('Nuevo'))
    partner_id = fields.Many2one('res.partner', string='Cliente / Laboratorio', required=True, tracking=True)
    
    comodato_type = fields.Selection([
        ('gases', 'Gases (Pack Mixto)'),
        ('quimica', 'Química (Alto Volumen)')
    ], string='Tipo de Comodato', required=True, tracking=True)

    date_start = fields.Date(string='Fecha de Inicio', required=True, default=fields.Date.context_today, tracking=True)
    date_end = fields.Date(string='Fecha de Fin', tracking=True)
    
    update_rule = fields.Selection([
        ('ipc_trimestral', 'Trimestral por IPC'),
        ('fijo', 'Fijo / Sin actualización')
    ], string='Regla de Actualización', default='ipc_trimestral', tracking=True)

    state = fields.Selection([
        ('draft', 'Borrador'),
        ('active', 'Activo / En Curso'),
        ('done', 'Finalizado'),
        ('cancelled', 'Cancelado')
    ], string='Estado', default='draft', tracking=True)

    line_ids = fields.One2many('avan.comodato.line', 'comodato_id', string='Canasta de Productos/Servicios')
    picking_ids = fields.One2many('stock.picking', 'comodato_id', string='Despachos Parciales', readonly=True)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _('Nuevo')) == _('Nuevo'):
                # Idealmente aquí se asocia una secuencia ir.sequence (ej. COM-0001)
                vals['name'] = self.env['ir.sequence'].next_by_code('avan.comodato') or _('Nuevo')
        return super(AvanComodato, self).create(vals_list)

    def action_activate(self):
        for record in self:
            if not record.line_ids:
                raise ValidationError(_("No puedes activar un comodato sin productos en la canasta."))
            record.state = 'active'

    def action_cancel(self):
        for record in self:
            record.state = 'cancelled'


class AvanComodatoLine(models.Model):
    _name = 'avan.comodato.line'
    _description = 'Línea de Canasta de Comodato'

    comodato_id = fields.Many2one('avan.comodato', string='Comodato', ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Producto / Insumo', required=True)
    
    qty_contracted = fields.Float(string='Cantidad Contratada', required=True, default=1.0)
    qty_delivered = fields.Float(string='Cantidad Entregada', readonly=True, default=0.0)
    qty_pending = fields.Float(string='Pendiente de Entrega', compute='_compute_qty_pending', store=True)

    @api.depends('qty_contracted', 'qty_delivered')
    def _compute_qty_pending(self):
        for line in self:
            line.qty_pending = line.qty_contracted - line.qty_delivered

    @api.constrains('qty_contracted', 'qty_delivered')
    def _check_excedentes(self):
        for line in self:
            if line.qty_delivered > line.qty_contracted:
                # Registra un mensaje automático en el chatter para que Administración de Ventas (Sofía) detecte el excedente
                mensaje = _("⚠️ Alerta de Excedente: Se han entregado %s unidades del producto '%s', superando las %s contratadas.") % (
                    line.qty_delivered, line.product_id.display_name, line.qty_contracted
                )
                line.comodato_id.message_post(body=mensaje, message_type='notification')