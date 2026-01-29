# -*- coding: utf-8 -*-
from odoo import models, fields, api


class ServiceOrderWizard(models.TransientModel):
    _name = 'inmoser.service.order.wizard'
    _description = 'Service Order Wizard'

    service_order_id = fields.Many2one(
        'inmoser.service.order',
        string='Service Order',
        required=True
    )
    
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        related='service_order_id.partner_id',
        readonly=True
    )
    
    equipment_id = fields.Many2one(
        'inmoser.service.equipment',
        string='Equipment',
        related='service_order_id.equipment_id',
        readonly=True
    )
    
    technician_id = fields.Many2one(
        'hr.employee',
        string='Technician',
        domain="[('is_technician', '=', True)]"
    )
    
    scheduled_date = fields.Datetime(
        string='Scheduled Date',
        required=True
    )
    
    notes = fields.Text(
        string='Notes'
    )
    
    @api.model
    def default_get(self, fields):
        res = super(ServiceOrderWizard, self).default_get(fields)
        service_order_id = self.env.context.get('active_id')
        if service_order_id:
            service_order = self.env['inmoser.service.order'].browse(service_order_id)
            res['service_order_id'] = service_order.id
            res['technician_id'] = service_order.assigned_technician_id.id
            res['scheduled_date'] = service_order.scheduled_date
        return res
    
    def action_assign(self):
        """Assign the service order to the selected technician"""
        self.service_order_id.write({
            'assigned_technician_id': self.technician_id.id,
            'scheduled_date': self.scheduled_date,
            'notes': self.notes,
            'state': 'assigned'
        })
        return {'type': 'ir.actions.act_window_close'}
