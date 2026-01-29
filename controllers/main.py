# -*- coding: utf-8 -*-
from odoo import http
from odoo.http import request

class MainController(http.Controller):
    @http.route('/service', type='http', auth='public', website=True)
    def service_home(self, **kw):
        """Página de inicio pública para servicios"""
        return request.render('inmoser_service_order.service_home_template', {})
