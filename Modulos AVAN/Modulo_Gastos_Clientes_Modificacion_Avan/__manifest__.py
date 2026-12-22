{
    'name': 'Gastos de Viáticos por Cliente (Sin Refacturar)',
    'version': '19.0.1.0.0',
    'category': 'Human Resources/Expenses',
    'summary': 'Permite asociar clientes a los gastos de viáticos/combustibles para imputar costos analíticos sin activar refacturación comercial.',
    'author': 'Avan',
    'depends': ['hr_expense', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'data/hr_expense_breakdown_concept_data.xml',
        'views/hr_expense_views.xml',
        'views/hr_expense_tag_views.xml',
        'views/res_partner_views.xml',
    ],
    'installable': True,
    'application': False,
    'license': 'LGPL-3',
}
