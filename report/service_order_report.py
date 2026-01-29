# -*- coding: utf-8 -*-
from odoo import models, api


class ServiceOrderReport(models.AbstractModel):
    _name = 'report.inmoser_service_order.service_order_report_template'
    _description = 'Service Order Report'

    @api.model
    def _get_report_values(self, docids, data=None):
        docs = self.env['inmoser.service.order'].browse(docids)
        return {
            'doc_ids': docs.ids,
            'doc_model': 'inmoser.service.order',
            'docs': docs,
            'data': data,
        }
