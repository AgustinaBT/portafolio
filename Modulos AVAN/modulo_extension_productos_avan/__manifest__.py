{
    'name': 'Modulo_extension_kit_inicio_Avan',
    'version': '19.0.1.0.3',
    'category': 'Sales/Product',
    'summary': 'Extiende los productos para permitir kits de inicio agregados automáticamente a las cotizaciones',
    'description': """
        Módulo de extensión de productos para AVAN:
        - Agrega casilla 'Kit de inicio' en la ficha de producto.
        - Pestaña dinámica para definir componentes del kit.
        - Carga automática e inteligente de componentes con precio cero al agregar el producto a un pedido de venta.
        - Mantiene sincronizadas las cantidades del kit con la del producto principal.
        - Elimina automáticamente los componentes si se remueve el producto principal.
        - Formato diferenciado para componentes del kit en cotizaciones de venta y reportes PDF.
    """,
    'author': 'AVAN',
    'depends': [
        'product',
        'sale',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/product_template_views.xml',
        'views/sale_order_views.xml',
        'views/sale_report_templates.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
