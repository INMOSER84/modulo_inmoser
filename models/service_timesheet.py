# -*- coding: utf-8 -*-
from odoo import models, fields, api

class InmoserServiceTimesheet(models.Model):
    _name = 'inmoser.service.timesheet'
    _description = 'Service Timesheet'
    _order = 'date_start desc'

    service_order_id = fields.Many2one(
        'inmoser.service.order',
        string='Service Order',
        required=True,
        ondelete='cascade'
    )
    
    employee_id = fields.Many2one(
        'hr.employee',
        string='Technician',
        required=True
    )
    
    date_start = fields.Datetime(
        string='Start Date',
        required=True
    )
    
    date_end = fields.Datetime(
        string='End Date'
    )
    
    duration = fields.Float(
        string='Duration (hours)',
        compute='_compute_duration',
        store=True
    )
    
    description = fields.Text(
        string='Work Description',
        required=True
    )
    
    @api.depends('date_start', 'date_end')
    def _compute_duration(self):
        for timesheet in self:
            if timesheet.date_start and timesheet.date_end:
                delta = timesheet.date_end - timesheet.date_start
                timesheet.duration = delta.total_seconds() / 3600
            else:
                timesheet.duration = 0.0
