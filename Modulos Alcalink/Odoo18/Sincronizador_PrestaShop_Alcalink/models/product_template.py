from odoo import models, fields

class ProductTemplate(models.Model):
    _inherit = 'product.template'

     # --- CAMPO PARA LA GALERÍA DE IMÁGENES ---
    image_gallery_ids = fields.One2many(
        comodel_name='product.image',
        inverse_name='product_tmpl_id',
        string='Galería de Imágenes'
    )

    short_description = fields.Html(string="Resumen")

    #Campos SEO para productos
    meta_title = fields.Char(string="Meta Título Productos")
    meta_description = fields.Text(string="Meta Descripción Productos", max_length=21844)
    
    # cambios paco: comentar campo meta_keywords
    # meta_keywords = fields.Many2many(
    #     comodel_name='product.meta.keyword',
    #     string='Meta Palabras Clave Productos'
    # )


    # Campos adicionales para productos
    # cambios paco: comentar campo video_url
    # video_url = fields.Char(string="Video del Producto (URL)")
    extra_shipping_cost = fields.Float(string="Costo de Envío Adicional")


     # Nuevo campo para la marca
    brand_id = fields.Many2one(
        comodel_name='product.brand',
        string='Marca',
        index=True,
        ondelete='restrict' # o 'set null' si prefieres que al borrar una marca, los productos queden sin marca
    )

     # NUEVO CAMPO PARA CATEGORÍAS MÚLTIPLES
    additional_category_ids = fields.Many2many(
        comodel_name='product.category',  # El modelo con el que se relaciona
        relation='product_template_additional_category_rel',  # Nombre de la tabla intermedia (opcional pero recomendado)
        column1='product_template_id',  # Nombre de la columna para este modelo en la tabla intermedia (opcional)
        column2='category_id',  # Nombre de la columna para el otro modelo en la tabla intermedia (opcional)
        string='Categorías Adicionales',
        help="Selecciona categorías adicionales a las que pertenece este producto."
    )

    # --- 7º/ COMPORTAMIENTO SIN EXISTENCIAS ---
    out_of_stock_behavior = fields.Selection([
        ('general_parameter', 'Parámetro General'),
        ('deny_orders', 'Denegar Pedidos'),
        ('allow_orders', 'Permitir Pedidos')
    ], string="Cuando no haya existencias", default='general_parameter')

    # --- 8º/ CAMPO EN OFERTA ---
    on_sale = fields.Boolean(string="En oferta")

    # --- 9º/ ARTÍCULO DESTACADO ---
    is_featured = fields.Boolean(string="Artículo destacado")

    # --- 10º/ DIMENSIONES ---
    product_length = fields.Float(string="Largo")
    product_width = fields.Float(string="Ancho")
    product_height = fields.Float(string="Alto")

    # --- 11º/ CANTIDAD MÍNIMA (PLANTILLA) ---
    min_order_quantity = fields.Integer(string="Cantidad mínima de pedido", default=1)

    # --- 13º/ MENSAJES DE STOCK ---
    in_stock_message = fields.Char(string="Mensaje con stock")
    out_of_stock_message = fields.Char(string="Mensaje sin stock")

# --- PRODUCTOS RELACIONADOS ---
    related_product_ids = fields.Many2many(
        'product.template',                # El modelo con el que se relaciona
        'product_template_related_rel',    # Nombre de la tabla de relación
        'product_id',                      # Columna para el registro actual
        'related_product_id',              # Columna para el registro relacionado
        string='Productos Relacionados')
    

    # --- FICHEROS ANEXOS ---
    attachment_ids = fields.Many2many(
        'product.attachment',
        'product_template_attachment_rel',
        'product_template_id',
        'attachment_id',
        string='Ficheros Anexos',
        help="Asigna ficheros (manuales, guías, etc.) a este producto."
    )

    # --- ¡NUEVO CAMPO DE CARACTERÍSTICAS! ---
    feature_line_ids = fields.One2many(
        comodel_name='product.template.feature.line',
        inverse_name='product_tmpl_id',
        string='Características del Producto',
        help="Define las características (pares clave-valor) de este producto, similar a PrestaShop."
    )


    # cambios paco: añadir campo upload_to_ps
    # Nuevo campo para indicar si el producto debe subirse a prestashop
    upload_to_ps = fields.Boolean(
        string='Subir a PrestaShop',
        default=True,
        help="Marca esta casilla para indicar que el producto debe subirse a PrestaShop."
    )

    # cambios paco: Campo estado de producto
    # NUEVO CAMPO DE ESTADO
    condition = fields.Selection(
        selection=[
            ('new', 'Nuevo'),
            ('used', 'Usado'),
            ('refurbished', 'Reacondicionado'),
        ],
        string='Estado',
        default='new',
        required=True,
        help="Indica el estado físico o comercial del producto."
    )

    # cambios paco: añadir campo available_for_order
    # Nuevo campo para indicar si el producto está disponible para pedidos
    available_for_order = fields.Boolean(
        string='Disponible para pedidos',
        default=True,
        help="Marca esta casilla para indicar que el producto está disponible para pedidos."
    )

    # cambios paco: Campo visibilidad
    # NUEVO CAMPO DE VISIBILIDAD
    visibility = fields.Selection(
        selection=[
            ('both', 'Toda la tienda'),
            ('catalog', 'Sólo Catálogo'),
            ('search', 'Sólo resultados de búsqueda'),
            ('none', 'Oculto'),
        ],
        string='Visible en',
        default='both',
        required=True,
        help="¿Dónde deseas que aparezca el producto?"
    )

    # cambios paco: añadir campo show_price
    # Nuevo campo para indicar si el producto tiene que mostrar el precio
    show_price = fields.Boolean(
        string='Mostrar precio',
        default=True,
        help="Marca esta casilla para indicar que el producto debe mostrar el precio en la web."
    )

