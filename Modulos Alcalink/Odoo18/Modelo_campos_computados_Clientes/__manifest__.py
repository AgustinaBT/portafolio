# -*- coding: utf-8 -*-
{
    'name': "Alcalink - Campos Computados en Contactos",
    'summary': """
        Agrega campos computados a la vista de Contactos,
        como la fecha de la última factura.""",
    'description': """
        Este módulo hereda el modelo res.partner y su vista de formulario
        para agregar nuevos campos con información relevante calculada,
        como la fecha de la última factura del cliente.
    """,
    'author': "Alcalink",
    'website': "https://www.alcalink.com",
    'category': 'Sales/CRM',
    'version': '18.0.1.0.0',
    'depends': ['contacts', 'account', 'sale', 'stock'],

    'data': [
        'views/res_partner_view.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}