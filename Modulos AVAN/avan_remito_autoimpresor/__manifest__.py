{
    'name': 'Fecha de Vencimiento en Remito Autoimpresor AVAN',
    'version': '19.0.1.0.0',
    'category': 'Inventory',
    'summary': 'Agrega fecha de vencimiento al remito autoimpresor de Odoo',
    'description': """
        Módulo para registrar e imprimir la fecha de vencimiento (expiration_date) 
        en la cabecera y el PDF de los Remitos (stock.picking).
    """,
    'author': 'AVAN',
    'depends': [
        'stock',
    ],
    'data': [
        'views/stock_picking_views.xml',
        'report/report_deliveryslip.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
