# -*- coding: utf-8 -*-
from odoo import models, fields, api

class InmoserTechnicianSchedule(models.Model):
    _name = 'inmoser.technician.schedule'
    _description = 'Technician Schedule'
    _order = 'date_start'

    technician_id = fields.Many2one(
        'hr.employee',
        string='Technician',
        required=True,
        domain="[('is_technician', '=', True)]"
    )
    
    service_order_id = fields.Many2one(
        'inmoser.service.order',
        string='Service Order'
    )
    
    date_start = fields.Datetime(
        string='Start Date',
        required=True
    )
    
    date_end = fields.Datetime(
        string='End Date',
        required=True
    )
    
    state = fields.Selection([
        ('available', 'Available'),
        ('busy', 'Busy'),
        ('off_duty', 'Off Duty')
    ], string='Status', default='available', required=True)
    
    notes = fields.Text(string='Notes')
    
    @api.constrains('date_start', 'date_end')
    def _check_dates(self):
        for schedule in self:
            if schedule.date_start and schedule.date_end and schedule.date_start > schedule.date_end:
                raise models.ValidationError('Start date must be before end date.')
    
    @api.constrains('technician_id', 'date_start', 'date_end')
    def _check_overlap(self):
        for schedule in self:
            if schedule.state == 'busy':
                # Check for overlapping schedules
                overlap = self.search([
                    ('id', '!=', schedule.id),
                    ('technician_id', '=', schedule.technician_id.id),
                    ('state', '=', 'busy'),
                    ('date_start', '<', schedule.date_end),
                    ('date_end', '>', schedule.date_start)
                ])
                if overlap:
                    raise models.ValidationError('Technician is already scheduled during this time period.')
