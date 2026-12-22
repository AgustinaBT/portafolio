# __manifest__.py
{
    'name': 'Extensión Contactos - Alcalink',
    'version': '18.0.1.0.0',  # Aquí cambias la versión a un formato compatible con Odoo 18
    'category': 'Extra Tools',
    'summary': 'Extiende la vista de contactos con información de la web.',
    'author': 'Alcalink',
    'license': 'LGPL-3',  # Aquí defines la licencia (por ejemplo, LGPL-3, MIT, etc.)
    'depends': ['base', 'contacts', 'project'],  
    'data': [
        'views/res_partner_view.xml',
          # La vista que modificaremos
    ],
    'installable': True,
    'auto_install': False,
}
