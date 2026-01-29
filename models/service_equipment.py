# -*- coding: utf-8 -*-
import base64
import io
import qrcode

from odoo import models, fields, api

class InmoserServiceEquipment(models.Model):
    _name = 'inmoser.service.equipment'
    _description = 'Service Equipment'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    name = fields.Char(required=True, tracking=True)
    company_id = fields.Many2one(
        'res.company',
        default=lambda self: self.env.company,
        required=True
    )
    partner_id = fields.Many2one(
        'res.partner',
        string='Customer',
        required=True,
        tracking=True,
        check_company=True
    )
    serial_number = fields.Char(string='Serial Number', required=True, tracking=True)
    model = fields.Char(string='Model', tracking=True)
    manufacturer = fields.Char(string='Manufacturer', tracking=True)
    installation_date = fields.Date(string='Installation Date', tracking=True)
    warranty_expiration_date = fields.Date(string='Warranty Expiration', tracking=True)
    location = fields.Char(string='Location', tracking=True)
    notes = fields.Text(string='Notes')
    qr_code = fields.Binary(readonly=True)
    service_count = fields.Integer(compute='_compute_service_count')
    service_order_ids = fields.One2many(
        'inmoser.service.order',
        'equipment_id',
        string='Service Orders'
    )

    # Restricción SQL para serial_number único por compañía
    _sql_constraints = [
        ('serial_number_unique', 'unique(serial_number, company_id)', 'Serial number must be unique per company!'),
    ]

    def action_generate_qr(self):
        self.ensure_one()
        qr = qrcode.make(self.name)
        buffer = io.BytesIO()
        qr.save(buffer, format='PNG')
        self.qr_code = base64.b64encode(buffer.getvalue())

    @api.depends('service_order_ids')
    def _compute_service_count(self):
        data = self.env['inmoser.service.order'].read_group(
            [('equipment_id', 'in', self.ids)],
            ['equipment_id'],
            ['equipment_id']
        )
        mapped_data = {d['equipment_id'][0]: d['equipment_id_count'] for d in data}
        for rec in self:
            rec.service_count = mapped_data.get(rec.id, 0)

    @api.model_create_multi
    def create(self, vals_list):
        """
        Create new service equipment records and automatically generate their QR codes.
        """
        records = super().create(vals_list)
        for record in records:
            record.action_generate_qr()
        return records
