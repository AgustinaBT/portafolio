{
    'name': "Modulo Albaranes Consolidación (Alcalink)",
    'summary': """
        Permite consolidar múltiples pedidos de venta en un solo albarán
        de entrega.""",
    'description': """
        Añade una acción en la vista de Pedidos de Venta para seleccionar
        varios pedidos y crear una única entrega (stock.picking) que
        contenga todas las líneas de producto de los pedidos seleccionados.
    """,
    'author': "Alcalink",
    'website': "https://www.alcalink.com", # (Puedes cambiar esto)
    'category': 'Inventory/Delivery',
    'version': '19.0.1.0.0',
    'license': 'OPL-1', # O 'AGPL-3' si lo prefieres

    # Dependencias: Necesitamos 'sale_management' y 'stock'
    'depends': ['sale_management', 'stock', 'sale_stock'],

    # Archivos de datos (Vistas) que se cargarán
   'data': [
        'security/ir.model.access.csv',
        'wizard/consolidation_wizard_views.xml',
        'views/sale_order_views.xml',
        'views/stock_picking_views.xml',
        'views/delivery_format_views.xml', # (Actualizado)
        'views/account_move_views.xml',    # (Nuevo)
        'views/report_deliveryslip.xml',
        'views/report_invoice.xml',        # (Nuevo)
    ],
    'installable': True,
    'application': False,
}