# -*- coding: utf-8 -*-
{
    'name': "Modulo Campos Productos",
    'summary': "Campos técnicos adicionales en ficha de producto",
    'description': """
        Agrega especificaciones técnicas (Peso, Mandril, Diámetro, Espesor, Scrap)
        en la pestaña de Información General del producto.
    """,
    'author': "Alcalink",
    'website': "https://www.alcalink.com",
    'category': 'Inventory/Product',
    'version': '19.0.1.0.0',
    'depends': ['product'],
    'data': [
        'views/product_template_views.xml',
    ],
    'license': 'LGPL-3',
    'installable': True,
    'application': False,
}