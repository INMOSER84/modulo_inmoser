# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.exceptions import ValidationError

class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    service_order_ids = fields.One2many(
        'inmoser.service.order',
        'assigned_technician_id',
        string='Service Orders'
    )

    is_technician = fields.Boolean('Is Technician', default=True)
    technician_code = fields.Char(
        string='Technician Code',
        required=True,
        copy=False,
        readonly=True,
        index=True,
        default=lambda self: _('New')
    )

    technician_skill_level = fields.Selection([
        ('junior', 'Junior'),
        ('senior', 'Senior'),
        ('expert', 'Expert')
    ], string='Skill Level', default='junior')

    service_specialization_ids = fields.Many2many(
        'inmoser.service.type',
        string='Service Specializations'
    )

    experience_years = fields.Integer('Years of Experience', default=0)
    currency_id = fields.Many2one('res.currency', related='company_id.currency_id', readonly=True)
    service_hourly_rate = fields.Monetary('Service Hourly Rate', currency_field='currency_id')

    service_count = fields.Integer(
        'Service Count',
        compute='_compute_service_count',
        store=True
    )

    average_rating = fields.Float(
        'Average Rating',
        compute='_compute_average_rating',
        store=True
    )

    @api.depends('service_order_ids')
    def _compute_service_count(self):
        for employee in self:
            employee.service_count = len(employee.service_order_ids)

    @api.depends('service_order_ids.customer_satisfaction', 'service_order_ids.state')
    def _compute_average_rating(self):
        rating_map = {
            'very_poor': 1, 'poor': 2, 'average': 3,
            'good': 4, 'very_good': 5
        }
        for employee in self:
            # Solo tomamos órdenes terminadas y con calificación
            rated_orders = employee.service_order_ids.filtered(
                lambda r: r.state == 'done' and r.customer_satisfaction
            )
            if rated_orders:
                total_rating = sum(rating_map.get(o.customer_satisfaction, 0) for o in rated_orders)
                employee.average_rating = total_rating / len(rated_orders)
            else:
                employee.average_rating = False

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('is_technician', True) and (not vals.get('technician_code') or vals.get('technician_code') == _('New')):
                vals['technician_code'] = self.env['ir.sequence'].next_by_code('inmoser.technician.code') or _('New')
        return super().create(vals_list)
