# -*- coding: utf-8 -*-
{
    'name': "Campos Extra Alcalink",
    'summary': "Extensión de contactos con campos extra para Mercanautic de  Alcalink",
    'description': """
        Este módulo añade una pestaña 'Campos Extra' al modelo res.partner 
        con los campos: Otra dirección y Anuncio.
    """,
    'author': "Alcalink",
    'website': "https://www.alcalink.com",
    'category': 'Contacts',
    'version': '19.0.1.0.0',
    'license': 'AGPL-3',
    'depends': ['base', 'contacts', 'crm', 'project'],
    'data': [
        'views/res_partner_views.xml',
        'views/crm_lead_views.xml',
        'views/project_task_views.xml',
    ],
    'installable': True,
    'application': False,
}