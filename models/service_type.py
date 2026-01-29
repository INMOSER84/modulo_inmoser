# -*- coding: utf-8 -*-
from odoo import models, fields, api

class InmoserServiceType(models.Model):
    _name = 'inmoser.service.type'
    _description = 'Service Type'
    _order = 'sequence, name'

    name = fields.Char(string='Service Type', required=True, translate=True)
    code = fields.Char(string='Code', required=True)
    description = fields.Text(string='Description', translate=True)
    
    # Pricing
    base_price = fields.Float(string='Base Price', default=0.0)
    hourly_rate = fields.Float(string='Hourly Rate', default=0.0)
    
    # Estimated duration in hours
    estimated_duration = fields.Float(string='Estimated Duration (hours)', default=1.0)
    
    # Configuration
    requires_parts = fields.Boolean(string='Requires Parts', default=True)
    default_priority = fields.Selection([
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent')
    ], string='Default Priority', default='normal')
    
    # UI
    color = fields.Integer(string='Color Index', default=0)
    sequence = fields.Integer(string='Sequence', default=10)
    
    # Status
    active = fields.Boolean(string='Active', default=True)
    
    # Company
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
        required=True
    )
    
    _sql_constraints = [
        ('code_unique', 'unique(code, company_id)', 'Code must be unique per company!'),
    ]
