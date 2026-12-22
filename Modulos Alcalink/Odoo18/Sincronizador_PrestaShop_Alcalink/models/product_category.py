from odoo import models, fields

class ProductCategory(models.Model):
    _inherit = "product.category"

      # --- CAMPOS DE IMAGEN ---

    imagen_portada = fields.Image(
        string="Imagen de Portada",
        max_width=1024, max_height=1024
    )
    
    imagen_miniatura = fields.Image(
        string="Miniatura de la Categoría",
        max_width=512, max_height=512
    )
    imagen_miniatura_menu = fields.Image(
        string="Miniatura del Menú",
        max_width=512, max_height=512
    )
    # -------------------------------


    # CAMPO para ver los productos que tienen esta categoría como adicional
    m2m_product_template_ids = fields.Many2many(
        comodel_name='product.template',
        relation='product_template_additional_category_rel',  # DEBE ser el mismo nombre de tabla de relación que usaste en product.template
        column1='category_id',  # Nombre de la columna para product.category en la tabla de relación
        column2='product_template_id',  # Nombre de la columna para product.template en la tabla de relación
        string='Productos (Como Categoría Adicional)',
        readonly=True  # Generalmente es de solo lectura, ya que la asignación se hace desde el producto
    )


    short_description_category = fields.Html(string="Resumen")
    description_category = fields.Html(string="Descripción Larga")