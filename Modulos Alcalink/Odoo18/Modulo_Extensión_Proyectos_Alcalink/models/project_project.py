from odoo import models, fields, api

class ProjectProject(models.Model):
    _inherit = 'project.project'
    
    
    project_type = fields.Selection([
        ('operativo', 'Operativo'),
        ('administrativo', 'Administrativo'),
        ('comercial', 'Comercial'),
        ('gestion_interna', 'Gestión Interna'),
        ('formacion_e_innovacion', 'Formacion e innovación'),
        ('otros', 'Otros')
    ], string="Tipo de Proyecto", default=False)


    empleados_del_proyecto = fields.Many2many(
        comodel_name='hr.employee',
        relation='project_employee_rel', 
        column1='project_id', 
        column2='employee_id', 
        string="Empleados del Proyecto"
    )


    departamentos_implicados = fields.Many2many(
        'hr.department', 
        string='Departamentos Implicados', 
        widget='many2many_tags',
    )

    departamento_responsable = fields.Many2one(
        'hr.department',
        string='Departamento Responsable',
    )

    precio_del_proyecto = fields.Monetary(
        string="Precio del Proyecto",
        currency_field='currency_id', 
        default=0.0,
    )
    
    descripcion_interna = fields.Html(string='Descripción interna', sanitize=False, strip_style=False)

    tiempo_total_asignado_tareas = fields.Float(
        string="Tiempo Total Asignado a Tareas",
        compute='_compute_tiempo_total_asignado_tareas',
        store=True,
        help="Suma total de las horas asignadas de todas las tareas del proyecto."
    )

    @api.depends('task_ids.allocated_hours')
    def _compute_tiempo_total_asignado_tareas(self):
        for project in self:
            project.tiempo_total_asignado_tareas = sum(project.task_ids.mapped('allocated_hours'))


# --- CAMPOS DE FACTURA ---
    last_invoice_id = fields.Many2one(
        'account.move',
        string="Última Factura",
        compute='_compute_last_invoice_info'
    )

    last_invoice_payment_state = fields.Char(
        string="Estado de Pago Última Factura",
        compute='_compute_last_invoice_info'
    )

    invoice_summary = fields.Char(
        string="Resumen de Facturas",
        compute='_compute_last_invoice_info'
    )

    # =============================================================
    # ===== FUNCIÓN DE CÓMPUTO TOTALMENTE NUEVA (TU LÓGICA) =====
    # =============================================================
    def _compute_last_invoice_info(self):
        """
        Calcula la última factura y el resumen (Ej: PAGADAS 2/3)
        basándose en el Pedido de Venta (sale.order) vinculado al proyecto.
        """
        payment_state_map = {
            'not_paid': 'No pagada',
            'in_payment': 'En proceso de pago',
            'paid': 'Pagada',
            'partial': 'Parcialmente Pagada',
            'reversed': 'Revertida',
            'invoicing_legacy': 'Legado'
        }
        
        # Estados que contamos como "pagados"
        paid_states = ['paid', 'in_payment']

        for project in self:
            # Inicializamos por defecto
            project.last_invoice_id = False
            project.last_invoice_payment_state = False
            project.invoice_summary = False 

            # 1. Verificamos que el proyecto tenga el campo 'sale_line_id'
            #    (viene de 'sale_project') y que tenga un valor.
            if hasattr(project, 'sale_line_id') and project.sale_line_id:
                
                # 2. Obtenemos el Pedido de Venta (sale.order) padre
                sale_order = project.sale_line_id.order_id
                
                # 3. Buscamos todas las facturas de cliente (out_invoice)
                #    que estén publicadas (posted)
                all_invoices = sale_order.invoice_ids.filtered(
                    lambda inv: inv.move_type == 'out_invoice' and inv.state == 'posted'
                )

                if all_invoices:
                    # 4. Ordenamos para encontrar la última
                    sorted_invoices = all_invoices.sorted(key=lambda r: (r.invoice_date, r.id), reverse=True)
                    
                    # --- Asignamos la Última Factura ---
                    last_invoice = sorted_invoices[0]
                    project.last_invoice_id = last_invoice
                    project.last_invoice_payment_state = payment_state_map.get(
                        last_invoice.payment_state, last_invoice.payment_state
                    )

                    # --- Asignamos el Resumen "PAGADAS X/Y" ---
                    total_invoices_count = len(sorted_invoices)
                    
                    paid_invoices_count = len(sorted_invoices.filtered(
                        lambda inv: inv.payment_state in paid_states
                    ))
                    
                    project.invoice_summary = f"PAGADAS {paid_invoices_count}/{total_invoices_count}"