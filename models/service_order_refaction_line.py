# -*- coding: utf-8 -*-
from odoo import models, fields, api

class InmoserServiceOrderRefactionLine(models.Model):
    _name = 'inmoser.service.order.refaction.line'
    _description = 'Service Order Refaction Line'
    _order = 'service_order_id, id'

    service_order_id = fields.Many2one(
        'inmoser.service.order',
        string='Service Order',
        required=True,
        ondelete='cascade'
    )
    
    product_id = fields.Many2one(
        'product.product',
        string='Product',
        required=True
    )
    
    description = fields.Text(string='Description')
    
    quantity = fields.Float(
        string='Quantity',
        default=1.0,
        required=True
    )
    
    unit_price = fields.Float(
        string='Unit Price',
        required=True
    )
    
    total_price = fields.Float(
        string='Total Price',
        compute='_compute_total_price',
        store=True
    )
    
    used = fields.Boolean(
        string='Used',
        default=False
    )
    
    notes = fields.Text(string='Notes')
    
    @api.depends('quantity', 'unit_price')
    def _compute_total_price(self):
        for line in self:
            line.total_price = line.quantity * line.unit_price
    
    @api.onchange('product_id')
    def _onchange_product_id(self):
        if self.product_id:
            self.description = self.product_id.description_sale or self.product_id.name
            self.unit_price = self.product_id.list_price
