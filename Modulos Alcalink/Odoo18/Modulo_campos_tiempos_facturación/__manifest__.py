# -*- coding: utf-8 -*-
{
    'name': 'Campos tiempos Facturación para Proyectos',
    'version': '1.0',
    'summary': 'Añade campos calculados de tiempo y coste en la vista de proyecto.',
    'author': 'Alcalink',
    'website': 'https://www.tuweb.com',
    'category': 'Project',
    'depends': [
        'project',
        'hr_timesheet',
        'project_enterprise',
        'sale_project',
    ],
    'data': [
        # Carga de archivos XML (vistas)
        'views/project_view.xml',
        'views/project_kanban_view.xml',  
        
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}