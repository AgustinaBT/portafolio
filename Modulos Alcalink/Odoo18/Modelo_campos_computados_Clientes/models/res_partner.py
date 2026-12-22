# -*- coding: utf-8 -*-
from odoo import models, fields, api
from datetime import date
# from odoo.osv.expression import F  <--- 1. YA NO NECESITAMOS ESTA LÍNEA (la borramos)

class ResPartner(models.Model):
    # Heredamos el modelo 'res.partner'
    _inherit = 'res.partner'

    # --- CAMPOS DE FACTURACIÓN (YA EXISTENTES) ---
    custom_last_invoice_date = fields.Date(
        string="Fecha Última Factura ",
        compute='_compute_custom_invoice_stats',
        store=False
    )
    custom_total_spent = fields.Monetary(
        string="Total Gastado",
        compute='_compute_custom_invoice_stats',
        currency_field='company_currency_id',
        store=False
    )
    company_currency_id = fields.Many2one(
        'res.currency', 
        string="Moneda de Compañía",
        compute='_compute_company_currency',
        store=False
    )
    custom_total_spent_current_year = fields.Monetary(
        string="Total Gastado (Año Actual)",
        compute='_compute_custom_invoice_stats',
        currency_field='company_currency_id',
        store=False
    )

    # --- CAMPO 5: NUEVO "Valor No Entregado" ---
    custom_undelivered_value = fields.Monetary(
        string="Valor No Entregado (P. Unit.)",
        compute='_compute_custom_undelivered_value',
        currency_field='company_currency_id',
        store=False,
        help="Suma el valor (sin impuestos, basado en P. Unit.) de todas las unidades "
             "en pedidos confirmados que aún no se han entregado."
    )

    # --- MÉTODO 1: Cómputo Helper de Moneda ---
    @api.depends('company_id')
    def _compute_company_currency(self):
        for partner in self:
            partner.company_currency_id = partner.company_id.currency_id or self.env.company.currency_id

    # --- MÉTODO 2: Cómputo de Estadísticas de Facturas ---
    @api.depends(
        'company_id.currency_id',
        'commercial_partner_id.invoice_ids.invoice_date',
        'commercial_partner_id.invoice_ids.state',
        'commercial_partner_id.invoice_ids.amount_total_signed'
    )
    def _compute_custom_invoice_stats(self):
        today = fields.Date.today()
        year_start = today.replace(month=1, day=1)
        year_end = today.replace(month=12, day=31)

        for partner in self:
            commercial_partner = partner.commercial_partner_id
            partner_ids_to_search = [commercial_partner.id]
            partner_ids_to_search.extend(commercial_partner.child_ids.ids)

            base_domain = [
                ('partner_id', 'in', partner_ids_to_search), 
                ('state', '=', 'posted'),
                ('move_type', 'in', ['out_invoice', 'out_refund']),
            ]
            field_to_sum = 'amount_total_signed'

            # CÁLCULO 1: Última Fecha
            last_invoice = self.env['account.move'].search(base_domain, order='invoice_date DESC', limit=1)
            partner.custom_last_invoice_date = last_invoice.invoice_date if last_invoice else False

            # CÁLCULO 2: Total Histórico
            read_group_data = self.env['account.move'].read_group(domain=base_domain, fields=[field_to_sum], groupby=[])
            partner.custom_total_spent = read_group_data[0][field_to_sum] if read_group_data else 0.0

            # CÁLCULO 3: Total Año Actual
            year_domain = base_domain + [('invoice_date', '>=', year_start), ('invoice_date', '<=', year_end)]
            year_read_group_data = self.env['account.move'].read_group(domain=year_domain, fields=[field_to_sum], groupby=[])
            partner.custom_total_spent_current_year = year_read_group_data[0][field_to_sum] if year_read_group_data else 0.0

    # --- MÉTODO 3: Cómputo de Valor No Entregado (CORREGIDO) ---
    @api.depends(
        'commercial_partner_id.sale_order_ids.order_line.qty_delivered',
        'commercial_partner_id.sale_order_ids.order_line.product_uom_qty',
        'commercial_partner_id.sale_order_ids.order_line.price_unit',
        'commercial_partner_id.sale_order_ids.state'
    )
    def _compute_custom_undelivered_value(self):
        """
        Calcula el valor exacto (basado en precio unitario) de los
        productos pendientes de entrega.
        """
        for partner in self:
            commercial_partner = partner.commercial_partner_id
            partner_ids_to_search = [commercial_partner.id]
            partner_ids_to_search.extend(commercial_partner.child_ids.ids)

            # 2. Dominio: Líneas de pedidos que:
            #    - Pertenecen al partner comercial
            #    - El pedido está confirmado ('sale' o 'done')
            #    - (La comparación de qty_delivered vs product_uom_qty la haremos en Python)
            domain = [
                ('order_partner_id', 'in', partner_ids_to_search), 
                ('state', 'in', ['sale', 'done']),
                # ('qty_delivered', '<', F('product_uom_qty')), <--- 2. LÍNEA ELIMINADA
            ]
            
            # 3. Buscamos todas las líneas que cumplen el filtro
            all_lines = self.env['sale.order.line'].search(domain)
            
            total_value = 0.0
            
            # 4. Iteramos las líneas para calcular el valor exacto
            for line in all_lines:
                # --- 3. AÑADIMOS LA COMPROBACIÓN EN PYTHON ---
                if line.qty_delivered < line.product_uom_qty:
                    pending_qty = line.product_uom_qty - line.qty_delivered
                    total_value += pending_qty * line.price_unit
            
            partner.custom_undelivered_value = total_value