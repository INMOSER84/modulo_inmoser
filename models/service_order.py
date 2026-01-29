# -*- coding: utf-8 -*-
from odoo import models, fields, api, _, Command
from odoo.exceptions import ValidationError, UserError, AccessError
from datetime import timedelta
import secrets
import logging

_logger = logging.getLogger(__name__)

class InmoserServiceOrder(models.Model):
    _name = 'inmoser.service.order'
    _description = "Inmoser Service Order"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(
        string="Order Reference",
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("New"),
        tracking=True,
    )

    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
        index=True,
    )

    partner_id = fields.Many2one(
        "res.partner",
        string="Customer",
        required=True,
        tracking=True,
        check_company=True,
    )

    equipment_id = fields.Many2one(
        "inmoser.service.equipment",
        string="Equipment",
        required=True,
        tracking=True,
        check_company=True,
    )

    service_type_id = fields.Many2one(
        "inmoser.service.type",
        string="Service Type",
        required=True,
        tracking=True,
        check_company=True,
    )

    assigned_technician_id = fields.Many2one(
        "hr.employee",
        string="Technician",
        tracking=True,
        check_company=True,
    )

    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('done', 'Done'),
        ('cancelled', 'Cancelled')
    ], string='Status', readonly=True, copy=False, index=True, tracking=True, default='draft')

    priority = fields.Selection([
        ('low', 'Low'),
        ('normal', 'Normal'),
        ('high', 'High'),
        ('urgent', 'Urgent')
    ], string='Priority', default='normal', tracking=True)

    reported_fault = fields.Text(string="Reported Fault", tracking=True)
    diagnosis = fields.Text(string="Diagnosis", tracking=True)
    work_performed = fields.Text(string="Work Performed", tracking=True)
    notes = fields.Text(string="Internal Notes")
    
    scheduled_date = fields.Datetime(string="Scheduled Date", tracking=True)
    start_date = fields.Datetime(string="Start Date", readonly=True, tracking=True)
    end_date = fields.Datetime(string="End Date", readonly=True, tracking=True)
    
    duration = fields.Float(string="Duration (hours)", tracking=True)
    total_amount = fields.Monetary(string="Total Amount", currency_field='currency_id', tracking=True)
    
    currency_id = fields.Many2one('res.currency', related='company_id.currency_id', readonly=True)
    
    # Portal access
    portal_token = fields.Char(string="Portal Access Token", copy=False)
    portal_url = fields.Char(string="Portal URL", compute='_compute_portal_url')
    
    # Customer satisfaction
    customer_satisfaction = fields.Selection([
        ('very_poor', 'Very Poor'),
        ('poor', 'Poor'),
        ('average', 'Average'),
        ('good', 'Good'),
        ('very_good', 'Very Good')
    ], string="Customer Satisfaction", tracking=True)
    
    # Relations
    timesheet_ids = fields.One2many(
        'inmoser.service.timesheet',
        'service_order_id',
        string="Timesheets"
    )
    
    refaction_line_ids = fields.One2many(
        'inmoser.service.order.refaction.line',
        'service_order_id',
        string="Refactions"
    )
    
    _sql_constraints = [
        ('name_unique', 'unique(name, company_id)', 'Order Reference must be unique per company!'),
    ]

    @api.depends('portal_token')
    def _compute_portal_url(self):
        for order in self:
            if order.portal_token:
                order.portal_url = f'/my/service-order/{order.id}?access_token={order.portal_token}'
            else:
                order.portal_url = ''

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals.get('name') == _('New'):
                vals['name'] = self.env['ir.sequence'].next_by_code('inmoser.service.order') or _('New')
                # Generate portal access token
                vals['portal_token'] = secrets.token_hex(16)
        return super().create(vals_list)

    def action_confirm(self):
        """Confirm the service order"""
        self.write({'state': 'confirmed'})
        self._send_notification('confirmed')

    def action_assign(self):
        """Assign the service order to a technician"""
        if not self.assigned_technician_id:
            raise UserError(_("Please assign a technician before proceeding."))
        self.write({'state': 'assigned'})
        self._send_notification('assigned')

    def action_start(self):
        """Start the service order"""
        self.write({
            'state': 'in_progress',
            'start_date': fields.Datetime.now()
        })
        self._send_notification('in_progress')

    def action_done(self):
        """Mark the service order as done"""
        if not self.work_performed:
            raise UserError(_("Please enter the work performed before completing the service order."))
        
        self.write({
            'state': 'done',
            'end_date': fields.Datetime.now()
        })
        
        # Calculate duration if not set
        if not self.duration and self.start_date and self.end_date:
            self.duration = (self.end_date - self.start_date).total_seconds() / 3600
        
        # Calculate total amount if not set
        if not self.total_amount:
            self._calculate_total_amount()
        
        self._send_notification('done')

    def action_cancel(self):
        """Cancel the service order"""
        self.write({'state': 'cancelled'})
        self._send_notification('cancelled')

    def _calculate_total_amount(self):
        """Calculate the total amount based on service type and duration"""
        if self.service_type_id and self.duration:
            base_price = self.service_type_id.base_price or 0
            hourly_rate = self.service_type_id.hourly_rate or 0
            self.total_amount = base_price + (hourly_rate * self.duration)

    def _send_notification(self, state):
        """Send notification based on state change"""
        template = None
        if state == 'assigned':
            template = self.env.ref('inmoser_service_order.email_template_assigned_technician', False)
        elif state == 'done':
            template = self.env.ref('inmoser_service_order.email_template_service_completed', False)
        
        if template:
            template.send_mail(self.id, force_send=True)

    def _check_portal_token(self, token):
        """Check if the portal token is valid"""
        if not token or token != self.portal_token:
            raise AccessError(_("Invalid access token"))
        
        # Check if token has expired (7 days)
        if self.end_date and (fields.Datetime.now() - self.end_date).days > 7:
            raise AccessError(_("Access token has expired"))
