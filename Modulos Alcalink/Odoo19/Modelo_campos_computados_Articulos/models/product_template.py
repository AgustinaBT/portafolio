# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import date

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    # --- Definición de los campos ---
    
    unidades_vendidas_ano_anterior = fields.Float(
        string="Unidades Vendidas (Año Anterior)",
        compute='_compute_unidades_vendidas_historico',
        store=False, # Se calculará al vuelo
        help="Total de unidades vendidas el año natural anterior (N-1), "
             "basado en pedidos de venta confirmados."
    )

    unidades_vendidas_hace_dos_anos = fields.Float(
        string="Unidades Vendidas (N-2 Años)",
        compute='_compute_unidades_vendidas_historico',
        store=False,
        help="Total de unidades vendidas hace dos años naturales (N-2), "
             "basado en pedidos de venta confirmados."
    )

    unidades_vendidas_hace_tres_anos = fields.Float(
        string="Unidades Vendidas (N-3 Años)",
        compute='_compute_unidades_vendidas_historico',
        store=False,
        help="Total de unidades vendidas hace tres años naturales (N-3), "
             "basado en pedidos de venta confirmados."
    )

    # --- Método de Cómputo (Unificado) ---

    def _compute_unidades_vendidas_historico(self):
        """
        Calcula la cantidad de producto vendida en los últimos 3 años
        (N-1, N-2, N-3) y asigna los valores a los 3 campos.
        """
        
        # 1. Definir los años de interés
        ano_actual = date.today().year
        ano_anterior = ano_actual - 1
        hace_dos_anos = ano_actual - 2
        hace_tres_anos = ano_actual - 3
        
        anos_interes = {
            ano_anterior,
            hace_dos_anos,
            hace_tres_anos
        }

        # 2. Definir el rango de fechas (el período completo de 3 años)
        fecha_inicio_periodo = date(hace_tres_anos, 1, 1)
        fecha_fin_periodo = date(ano_anterior, 12, 31)

        # 3. Preparar el dominio de búsqueda para las líneas de venta
        sol_domain = [
            ('product_id.product_tmpl_id', 'in', self.ids),
            ('order_id.state', 'in', ['sale', 'done']),
            ('order_id.date_order', '>=', fecha_inicio_periodo),
            ('order_id.date_order', '<=', fecha_fin_periodo),
        ]

        # 4. Usar read_group para sumar eficientemente
        # Agrupamos por variante (product_id) Y por año de la orden
        sol_data = self.env['sale.order.line'].read_group(
            domain=sol_domain,
            fields=['product_id', 'product_uom_qty', 'order_id'],
            groupby=['product_id', 'order_id:year'] # Agrupación doble
        )

        # 5. Mapear las ventas de variantes a sus plantillas y por año
        
        # Mapa de {variant_id: template_id}
        variants = self.env['product.product'].search([('product_tmpl_id', 'in', self.ids)])
        variant_to_template_map = {v.id: v.product_tmpl_id.id for v in variants}

        # Mapa de {template_id: {año: total_qty}}
        template_qty_map = {
            template_id: {
                ano_anterior: 0.0,
                hace_dos_anos: 0.0,
                hace_tres_anos: 0.0
            }
            for template_id in self.ids
        }

        for data in sol_data:
            product_id = data['product_id'][0] # ID de la variante
            template_id = variant_to_template_map.get(product_id)
            
            if not template_id:
                continue

            qty = data['product_uom_qty']
            
            # El groupby 'order_id:year' devuelve el año como string
            year_str = data.get('order_id:year')
            if not year_str:
                continue
            
            year = int(year_str)

            # Añadir la cantidad al año correspondiente si es uno de los que buscamos
            if year in anos_interes:
                template_qty_map[template_id][year] += qty

        # 6. Asignar los valores calculados
        for template in self:
            totals_por_ano = template_qty_map.get(template.id, {})
            
            template.unidades_vendidas_ano_anterior = totals_por_ano.get(ano_anterior, 0.0)
            template.unidades_vendidas_hace_dos_anos = totals_por_ano.get(hace_dos_anos, 0.0)
            template.unidades_vendidas_hace_tres_anos = totals_por_ano.get(hace_tres_anos, 0.0)