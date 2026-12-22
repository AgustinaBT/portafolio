{
    'name': 'Modelo Campos Computados Articulos',
    'version': '18.0.1.0',
    'summary': 'Agrega campos computados analíticos a los artículos',
    'description': """
        Este módulo hereda de sale_management y agrega campos computados
        al modelo product.template sin usar campos de Studio.
        
        Campos agregados:
        - Unidades Vendidas (Año Anterior)
    """,
    'author': 'Alcalink',
    'category': 'Sales/Sales',
    'depends': [
        'sale_management', # Dependencia clave
    ],
    'data': [
        # Cargar el archivo de la vista
        'views/product_template_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}