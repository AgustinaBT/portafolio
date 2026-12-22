# -*- coding: utf-8 -*-
{
    'name': 'Modelo Divisor Horas Proyectos Alcalink',
    'version': '18.0.3.0.0', 
    'summary': 'Distribuye horas de una tarea a múltiples proyectos, dividiendo el tiempo y creando tareas de destino.',
    'description': """
        Este módulo mejora la gestión de partes de horas (timesheets) para una imputación de costos más precisa.

        Funcionalidades clave:
        - En una línea de parte de horas, permite seleccionar múltiples 'Proyectos de Destino'.
        - Un botón 'Dividir Tiempos' en la vista de la tarea procesa estas líneas.
        - El tiempo de la línea original se divide equitativamente entre todos los proyectos seleccionados.
        - El módulo crea automáticamente una copia de la tarea de origen en cada proyecto de destino si no existe una con el mismo nombre.
        - Las nuevas líneas de tiempo con el tiempo ya dividido se asignan a las tareas correspondientes en los proyectos de destino.
        - La línea de tiempo original es eliminada, completando la distribución.
        - Ideal para imputar costos de reuniones o actividades generales a los proyectos específicos que se beneficiaron de ese tiempo.
    """,
    'author': "Alcalink",
    'category': 'Project',
    'depends': [
        'project',
        'hr_timesheet',
        'timesheet_grid',
    ],
    'data': [
        'views/project_task_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}