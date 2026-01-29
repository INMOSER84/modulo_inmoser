# -*- coding: utf-8 -*-
from odoo import models, fields, api

class InmoserTechnicianInventory(models.Model):
    _name = 'inmoser.technician.inventory'
    _description = 'Technician Inventory'
    _order = 'technician_id, product_id'

    technician_id = fields.Many2one(
        'hr.employee',
        string='Technician',
        required=True,
        domain="[('is_technician', '=', True)]"
    )
    
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True
    )
    
    quantity = fields.Float(
        string='Quantity',
        default=0.0,
        required=True
    )
    
    min_quantity = fields.Float(
        string='Minimum Quantity',
        default=1.0
    )
    
    last_updated = fields.Datetime(
        string='Last Updated',
        default=fields.Datetime.now
    )
    
    notes = fields.Text(string='Notes')
    
    _sql_constraints = [
        ('technician_product_unique', 'unique(technician_id, product_id)', 'A technician can only have one inventory entry per product!'),
    ]
    
    @api.model
    def create(self, vals):
        record = super().create(vals)
        record.last_updated = fields.Datetime.now()
        return record
    
    def write(self, vals):
        if 'quantity' in vals:
            vals['last_updated'] = fields.Datetime.now()
        return super().write(vals)
