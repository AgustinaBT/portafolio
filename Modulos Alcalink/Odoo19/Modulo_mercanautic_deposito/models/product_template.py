from odoo import models, fields, api
from dateutil.relativedelta import relativedelta

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    es_segunda_mano = fields.Boolean(
        string="Es Segunda Mano (Depósito)",
        default=False,
        help="Marcar si este producto pertenece a un contrato de depósito. Habilita la pestaña de amortización."
    )

    # --- CAMPOS PARA GESTIÓN DE DEPÓSITO (MERCANAUTIC) ---

    fecha_deposito = fields.Date(
        string="Fecha de Depósito",
        help="Fecha de la firma del contrato y recepción de la mercancía. Fundamental para calcular la antigüedad."
    )

    tasacion_inicial = fields.Monetary(
        string="Tasación Inicial (Pactada)",
        # Odoo usará automáticamente el currency_id nativo del producto
        currency_field='currency_id',
        help="Precio original acordado con el cliente (Depositante). Valor fijo base para los cálculos."
    )

    coste_actual_proveedor = fields.Monetary(
        string="A Pagar al Proveedor (Hoy)",
        currency_field='currency_id',
        help="Valor actualizado que se debe al proveedor si se vende hoy. Calculado diariamente por acción planificada."
    )

    estado_amortizacion = fields.Selection([
        ('0_12', '0-12 Meses (100%)'),
        ('12_18', '12-18 Meses (75%)'),
        ('18_24', '18-24 Meses (50%)'),
        ('24_36', '24-36 Meses (25%)'),
        ('expired', 'Caducado (+36 Meses - 0€)')
    ], string="Estado Amortización", default='0_12', index=True,
       help="Indica en qué fase del contrato se encuentra el producto.")

    # --- NUEVOS CAMPOS (REQUERIMIENTOS CLIENTE) ---

    penalizacion_venta = fields.Boolean(
        string="Penalización por Descuento (10%)",
        default=False,
        help="Se marca automáticamente si al vender el producto se aplicó un descuento >= 10%."
    )

    factura_venta_id = fields.Many2one('account.move', string="Factura de Venta (Cliente)", readonly=True)
    liquidacion_id = fields.Many2one('account.move', string="Liquidación (Auto-Factura)", readonly=True)

    estado_venta = fields.Selection([
        ('disponible', 'En Depósito'),
        ('vendido', 'Vendido (Pendiente Liquidar)'),
        ('liquidado', 'Liquidado')
    ], string="Estado Flujo", default='disponible', compute='_compute_estado_venta', store=True)

    @api.depends('factura_venta_id', 'liquidacion_id')
    def _compute_estado_venta(self):
        for record in self:
            if record.liquidacion_id:
                record.estado_venta = 'liquidado'
            elif record.factura_venta_id:
                record.estado_venta = 'vendido'
            else:
                record.estado_venta = 'disponible'

    # --- LÓGICA DE NEGOCIO ---

    def _get_deposit_cost_at_date(self, date_reference):
        """ Calcula el coste teórico en una fecha específica siguiendo las reglas estrictas """
        self.ensure_one()
        if not self.fecha_deposito or not self.tasacion_inicial:
            return 0.0, '0_12'

        # Usamos relativedelta para precisión de calendario
        delta = relativedelta(date_reference, self.fecha_deposito)
        months_total = delta.years * 12 + delta.months
        days_extra = delta.days

        initial_price = self.tasacion_inicial
        
        # Regla estricta: 36 meses + 15 días (Requisito cliente)
        is_expired = False
        if months_total > 36:
            is_expired = True
        elif months_total == 36 and days_extra > 15:
            is_expired = True

        if is_expired:
            return 0.0, 'expired'
        
        # Tramos de amortización
        if months_total >= 24:
            base_cost = initial_price * 0.25 # 24-36 Meses
            state = '24_36'
        elif months_total >= 18:
            base_cost = initial_price * 0.50 # 18-24 Meses
            state = '18_24'
        elif months_total > 12:
            base_cost = initial_price * 0.75 # 12-18 Meses
            state = '12_18'
        else:
            base_cost = initial_price # 0-12 Meses
            state = '0_12'

        # REGLA DEL 10%: Si hubo descuento comercial alto, bajamos un 10% fijo de la tasación
        if self.penalizacion_venta:
            penalty_amount = initial_price * 0.10
            base_cost = max(0.0, base_cost - penalty_amount)

        return base_cost, state

    @api.model
    def _cron_update_deposit_costs(self):
        today = fields.Date.today()
        
        # Buscamos productos activos con contrato de depósito que NO han sido liquidados
        products = self.search([
            ('es_segunda_mano', '=', True),
            ('fecha_deposito', '!=', False),
            ('tasacion_inicial', '>', 0),
            ('liquidacion_id', '=', False) # Si ya se pagó, no tocamos el coste
        ])

        for product in products:
            # Si ya se vendió, la fecha de referencia es la fecha de venta, no hoy.
            # Esto congela el precio en el momento de la venta.
            ref_date = today
            if product.factura_venta_id:
                ref_date = product.factura_venta_id.invoice_date or today
            
            new_cost, new_state = product._get_deposit_cost_at_date(ref_date)

            # Escritura optimizada: Solo escribimos si el valor cambia
            vals = {}
            if product.estado_amortizacion != new_state:
                vals['estado_amortizacion'] = new_state
            
            # Usamos float_compare implícito o abs para evitar bucles por decimales
            if abs(product.coste_actual_proveedor - new_cost) > 0.01:
                vals['coste_actual_proveedor'] = new_cost
            
            if vals:
                product.write(vals)