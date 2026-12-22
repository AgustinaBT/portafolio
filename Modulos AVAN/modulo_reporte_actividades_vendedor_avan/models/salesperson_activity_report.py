from odoo import models, fields, tools

class SalespersonActivityReport(models.Model):
    _name = 'salesperson.activity.report'
    _description = 'Reporte de Actividades por Vendedor'
    _auto = False
    _order = 'date desc'

    user_id = fields.Many2one('res.users', string='Vendedor', readonly=True)
    date = fields.Date(string='Fecha', readonly=True)
    lead_count = fields.Integer(string='Leads', readonly=True)
    call_count = fields.Integer(string='Llamadas', readonly=True)
    meeting_count = fields.Integer(string='Visitas/Reuniones', readonly=True)
    
    activity_type = fields.Selection([
        ('lead', 'Lead Creado/Asignado'),
        ('meeting', 'Visita/Reunión (Calendario)'),
        ('call_scheduled', 'Llamada Programada (Pendiente)'),
        ('call_done', 'Llamada Realizada (Chatter)')
    ], string='Tipo de Actividad', readonly=True)
    
    res_model = fields.Char(string='Modelo Relacionado', readonly=True)
    res_id = fields.Integer(string='ID Registro', readonly=True)
    description = fields.Char(string='Detalle / Asunto', readonly=True)

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                SELECT
                    row_number() OVER () AS id,
                    combined.user_id,
                    combined.date,
                    combined.lead_count,
                    combined.call_count,
                    combined.meeting_count,
                    combined.activity_type,
                    combined.res_model,
                    combined.res_id,
                    combined.description
                FROM (
                    -- 1. Leads Creados o Asignados
                    SELECT
                        c.user_id AS user_id,
                        c.create_date::date AS date,
                        1 AS lead_count,
                        0 AS call_count,
                        0 AS meeting_count,
                        'lead'::varchar AS activity_type,
                        'crm.lead'::varchar AS res_model,
                        c.id AS res_id,
                        c.name AS description
                    FROM crm_lead c
                    WHERE c.user_id IS NOT NULL

                    UNION ALL

                    -- 2. Visitas y Reuniones registradas en el Calendario
                    SELECT
                        e.user_id AS user_id,
                        e.start::date AS date,
                        0 AS lead_count,
                        0 AS call_count,
                        1 AS meeting_count,
                        'meeting'::varchar AS activity_type,
                        'calendar.event'::varchar AS res_model,
                        e.id AS res_id,
                        e.name AS description
                    FROM calendar_event e
                    WHERE e.user_id IS NOT NULL

                    UNION ALL

                    -- 3. Llamadas Programadas y Pendientes (Actividades abiertas)
                    SELECT
                        a.user_id AS user_id,
                        a.date_deadline AS date,
                        0 AS lead_count,
                        1 AS call_count,
                        0 AS meeting_count,
                        'call_scheduled'::varchar AS activity_type,
                        a.res_model AS res_model,
                        a.res_id AS res_id,
                        COALESCE(a.summary, 'Llamada programada sin asunto') AS description
                    FROM mail_activity a
                    JOIN mail_activity_type t ON a.activity_type_id = t.id
                    WHERE t.category = 'phonecall' 
                       OR t.name::text ILIKE '%llam%' 
                       OR t.name::text ILIKE '%call%'

                    UNION ALL

                    -- 4. Llamadas Realizadas (Notas de llamadas registradas en el chatter)
                    SELECT
                        m.create_uid AS user_id,
                        m.date::date AS date,
                        0 AS lead_count,
                        1 AS call_count,
                        0 AS meeting_count,
                        'call_done'::varchar AS activity_type,
                        m.model AS res_model,
                        m.res_id AS res_id,
                        CASE 
                            WHEN m.subject IS NOT NULL AND m.subject != '' THEN m.subject
                            ELSE SUBSTRING(m.body FROM 1 FOR 100)
                        END AS description
                    FROM mail_message m
                    WHERE m.model IN ('crm.lead', 'res.partner')
                      AND m.message_type = 'comment'
                      AND (
                          m.body ILIKE '%llamada%' 
                          OR m.body ILIKE '%llamada realizada%' 
                          OR m.body ILIKE '%llamada telefónica%'
                          OR m.body ILIKE '%call%'
                          OR m.subject ILIKE '%llamada%'
                          OR m.subject ILIKE '%call%'
                      )
                ) AS combined
            )
        """)
