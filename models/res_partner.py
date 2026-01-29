# -*- coding: utf-8 -*-
from odoo import models, fields, api

class ResPartner(models.Model):
    _inherit = 'res.partner'

    # --- CAMPOS INVERSOS FALTANTES (AÑADIDOS) ---
    service_order_ids = fields.One2many(
        'inmoser.service.order',
        'partner_id',
        string='Service Orders'
    )
    equipment_ids = fields.One2many(
        'inmoser.service.equipment',
        'partner_id',
        string='Service Equipment'
    )

    # --- CAMPOS PERSONALIZADOS (sin prefijo x_) ---
    inmoser_service_contract = fields.Boolean(string='Has Service Contract', help="Check if the partner has an active service contract.")
    inmoser_contract_number = fields.Char(string='Contract Number', copy=False)
    inmoser_contract_expiry = fields.Date(string='Contract Expiry')
    inmoser_preferred_assigned_technician_id = fields.Many2one('hr.employee', string='Preferred Technician', domain="[('is_technician', '=', True)]")
    inmoser_service_priority = fields.Selection([('low', 'Low'), ('medium', 'Medium'), ('high', 'High'), ('urgent', 'Urgent')], string='Service Priority', default='medium')
    inmoser_service_notes = fields.Text(string='Service Notes')
    inmoser_max_concurrent_orders = fields.Integer(string='Max Concurrent Orders', default=1)
    inmoser_customer_code = fields.Char(string='Customer Code', copy=False)
    inmoser_preferred_service_hours = fields.Char(string='Preferred Service Hours')

    # --- CAMPOS COMPUTADOS (CON DEPENDENCIAS CORREGIDAS) ---
    equipment_count = fields.Integer(
        string='Equipment Count',
        compute='_compute_equipment_count',
        store=True
    )
    active_service_orders_count = fields.Integer(
        string='Active Service Orders',
        compute='_compute_active_service_orders_count',
        store=True
    )
    last_service_date = fields.Date(
        string='Last Service Date',
        compute='_compute_last_service_date',
        store=True
    )
    total_service_amount = fields.Monetary(
        string='Total Service Amount',
        compute='_compute_total_service_amount',
        store=True,
        currency_field='currency_id'
    )
    is_active_customer = fields.Boolean(
        string='Is Active Customer',
        compute='_compute_is_active_customer',
        store=True
    )

    # --- CAMPO FALTANTE (AÑADIDO AHORA) ---
    satisfaction_score = fields.Float(
        string='Satisfaction Score',
        compute='_compute_satisfaction_score',
        store=True,
        help="Average satisfaction score from all completed service orders."
    )

    _sql_constraints = [
        ('contract_number_company_unique', 'unique(inmoser_contract_number, company_id)', 'The contract number must be unique per company!'),
        ('customer_code_company_unique', 'unique(inmoser_customer_code, company_id)', 'The customer code must be unique per company!'),
    ]

    # --- MÉTODOS COMPUTADOS ---
    @api.depends('equipment_ids')
    def _compute_equipment_count(self):
        for partner in self:
            partner.equipment_count = len(partner.equipment_ids)

    @api.depends('service_order_ids.state')
    def _compute_active_service_orders_count(self):
        for partner in self:
            partner.active_service_orders_count = len(partner.service_order_ids.filtered(lambda so: so.state not in ('cancelled', 'done')))

    @api.depends('service_order_ids.end_date')
    def _compute_last_service_date(self):
        for partner in self:
            last_order = partner.service_order_ids.filtered(lambda so: so.state == 'done').sorted('end_date', reverse=True)
            partner.last_service_date = last_order[0].end_date.date() if last_order else False

    @api.depends('service_order_ids.total_amount')
    def _compute_total_service_amount(self):
        for partner in self:
            partner.total_service_amount = sum(partner.service_order_ids.mapped('total_amount'))

    @api.depends('service_order_ids', 'last_service_date')
    def _compute_is_active_customer(self):
        for partner in self:
            partner.is_active_customer = bool(partner.service_order_ids or partner.equipment_ids)

    # --- MÉTODO COMPUTADO FALTANTE (AÑADIDO AHORA) ---
    @api.depends('service_order_ids.customer_satisfaction')
    def _compute_satisfaction_score(self):
        for partner in self:
            done_orders = partner.service_order_ids.filtered(
                lambda so: so.state == 'done' and so.customer_satisfaction
            )
            if done_orders:
                rating_map = {
                    'very_poor': 1, 'poor': 2, 'average': 3,
                    'good': 4, 'very_good': 5
                }
                ratings = [rating_map.get(order.customer_satisfaction, 3) for order in done_orders]
                partner.satisfaction_score = sum(ratings) / len(ratings)
            else:
                partner.satisfaction_score = 0.0
