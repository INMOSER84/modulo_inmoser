# -*- coding: utf-8 -*-
from odoo import models, fields

class InmoserAuditLog(models.Model):
    _name = 'inmoser.audit.log'
    _description = 'Audit Log'
    _order = 'create_date desc'

    user_id = fields.Many2one('res.users', required=True, string="User")
    model_name = fields.Char(required=True, string="Model", index=True)
    record_id = fields.Integer(required=True, string="Record ID", index=True)
    action = fields.Char(required=True, string="Action", index=True)
    before = fields.Json(string="Before")
    after = fields.Json(string="After")
