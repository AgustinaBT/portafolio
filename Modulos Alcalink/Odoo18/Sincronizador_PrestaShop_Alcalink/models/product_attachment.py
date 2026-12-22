# -*- coding: utf-8 -*-

from odoo import models, fields

class ProductAttachment(models.Model):
    _name = 'product.attachment'
    _description = 'Ficheros Anexos de Productos'
    _order = 'name'

    name = fields.Char(
        string='Nombre', 
        required=True, 
        translate=True
    )
    description = fields.Text(
        string='Descripción', 
        translate=True
    )
    
    # --- El Fichero ---
    datas = fields.Binary(
        string='Fichero', 
        required=True
    )
    datas_fname = fields.Char(
        string='Nombre del Fichero'
    )

    # --- Relación inversa (opcional pero útil) ---
    product_tmpl_ids = fields.Many2many(
        'product.template',
        'product_template_attachment_rel',
        'attachment_id',
        'product_template_id',
        string='Productos Asignados',
        readonly=True
    )

    _sql_constraints = [
        ('name_uniq', 'unique (name)', "El nombre del fichero anexo ya existe."),
    ]