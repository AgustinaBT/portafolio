{
    'name': 'Mercanautic: Gestión de Depósito y Venta',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Sales',
    'summary': 'Automatización de contratos de depósito y amortización de mercancía.',
    'author': 'Alcalink',
    'depends': ['product', 'sale_management', 'stock'],
    'data': [
        'security/ir.model.access.csv',
        'views/product_template_views.xml',
        'wizard/deposit_settlement_wizard_views.xml', 
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}