{
    'name': 'Gestión de Comodatos AVAN',
    'version': '19.0.1.0.0',
    'category': 'Inventory/Comodatos',
    'summary': 'Módulo para la gestión integral de comodatos y entregas parciales a demanda',
    'description': """
        Este módulo resuelve la problemática logística y de contratos de Comodatos en AVAN:
        - Creación de Contratos Vivos por cliente (Comodatos de Gases y Química).
        - Control de cantidades contratadas vs. cantidades entregadas.
        - Asistente de Despacho (Wizard) para generar remitos de entregas parciales descontando stock físico.
        - Trazabilidad y vinculación directa con el modelo nativo stock.picking.
    """,
    'author': 'AVAN',
    'depends': [
        'base', 
        'mail',      # Necesario para el chatter, historial y actividades (mail.thread)
        'product',   # Necesario para el maestro de insumos y reactivos
        'stock',     # Fundamental para la logística, remitos y almacenes
    ],
    'data': [
        # 1. Siempre primero los permisos de seguridad
        'security/ir.model.access.csv',
        
        # 2. Vistas principales
        'views/avan_comodato_views.xml',
        
        # 3. Vistas del Wizard de despachos
        'wizard/avan_despacho_wizard_views.xml',
        
        # 4. Herencia de vistas nativas
        'views/stock_picking_views.xml',
        
        # 5. Menús y acciones (siempre al final para que las vistas ya existan)
        'views/menu_views.xml',
    ],
    'installable': True,
    'application': True, # Para que aparezca como una App principal en Odoo
    'license': 'LGPL-3',
}