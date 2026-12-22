{
    'name': 'Reporte de Actividades por Vendedor AVAN',
    'version': '19.0.1.0.0',
    'category': 'CRM',
    'summary': 'Consolida la visualización de Leads, llamadas y visitas por cada vendedor',
    'description': """
        Módulo de reportes y KPI para la gestión de equipos comerciales en AVAN:
        - Consolida Leads (crm.lead), Reuniones/Visitas (calendar.event) e interacciones/llamadas (mail.activity y mail.message).
        - Genera un modelo basado en SQL View para optimizar el rendimiento.
        - Ofrece vistas dinámicas de Tablas Pivote y Gráficos interactivos de barra/línea.
        - Permite filtrar y agrupar por vendedor, fechas y tipo de actividad de forma nativa.
    """,
    'author': 'AVAN',
    'depends': [
        'crm',
        'calendar',
        'mail',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/salesperson_activity_report_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
