{
    'name': 'Extensión de Comisiones de Ventas AVAN',
    'version': '19.0.2.0.0',
    'category': 'Sales/Commissions',
    'summary': 'Extiende las comisiones de ventas de Odoo para incorporar comisiones a Distribuidores, Representantes Técnicos y filtrado por Clientes.',
    'author': 'Avan',
    'depends': ['sale_commission', 'account', 'sale'],
    'data': [
        'security/ir.model.access.csv',
        'views/res_partner_views.xml',
        'views/sale_commission_plan_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
