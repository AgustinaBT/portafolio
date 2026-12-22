# __manifest__.py
{
    'name': 'Extensión Proyectos - Alcalink',
    'version': '18.0.1.0.0', 
    'category': 'Project',
    'summary': 'Extiende la vista de Tarjetas de Proyectos con información de la web.',
    'author': 'Alcalink',
    'license': 'LGPL-3',  
    'depends': ['project', 'timesheet_grid', 'account', 'project_account', 'analytic', 'sale', 'sale_project'],
    'data': [
    'views/project_project_views.xml',
    'views/view_project_kanban.xml',
    'views/project_task_kanban_view.xml' ,
    'views/project_task_form.xml' ],

    'installable': True,
    'auto_install': False,
}
