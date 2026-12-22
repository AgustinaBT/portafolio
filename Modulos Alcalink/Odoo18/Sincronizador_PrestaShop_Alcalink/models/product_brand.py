from odoo import models, fields

class ProductBrand(models.Model):
    _name = 'product.brand'
    _description = 'Product Brand'
    _order = 'name'

    name = fields.Char(string='Nombre de la Marca', required=True, translate=True)
    description = fields.Text(string='Descripción', translate=True)
    logo = fields.Image(string='Logo')
    product_ids = fields.One2many(
        comodel_name='product.template',
        inverse_name='brand_id',
        string='Productos'
    )
    products_count = fields.Integer(
        string='Número de productos',
        compute='_compute_products_count',
    )

    def _compute_products_count(self):
        for brand in self:
            brand.products_count = self.env['product.template'].search_count(
                [('brand_id', '=', brand.id)]
            )

    _sql_constraints = [
        ('name_uniq', 'unique (name)', "El nombre de la marca ya existe!"),
    ]


    #Campos SEO para Marcas
    meta_title = fields.Char(string="Meta Título Marcas", max_length=60)
    meta_description = fields.Text(string="Meta Descripción Marcas", max_length=160)