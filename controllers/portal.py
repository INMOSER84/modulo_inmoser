# -*- coding: utf-8 -*-
import logging
from odoo import http, _
from odoo.http import request
from odoo.addons.portal.controllers.portal import CustomerPortal, pager as portal_pager
from odoo.exceptions import AccessError

_logger = logging.getLogger(__name__)

class ServicePortal(CustomerPortal):
    """Portal controller for service orders"""

    def _prepare_portal_layout_values(self):
        """Prepare portal layout values with service order count"""
        values = super()._prepare_portal_layout_values()
        # Solo contar órdenes activas para el badge del portal
        domain = [('partner_id', '=', request.env.user.partner_id.id), ('state', '!=', 'cancelled')]
        values['service_order_count'] = request.env['inmoser.service.order'].search_count(domain)
        return values

    @http.route(['/my/service-orders', '/my/service-orders/page/<int:page>'], type='http', auth='user', website=True)
    def portal_my_service_orders(self, page=1, sortby=None, **kw):
        """Display list of service orders for current user"""
        values = self._prepare_portal_layout_values()
        ServiceOrder = request.env['inmoser.service.order']
        domain = [('partner_id', '=', request.env.user.partner_id.id)]

        # Paginación nativa de Odoo 18
        order_count = ServiceOrder.search_count(domain)
        pager = portal_pager(
            url="/my/service-orders",
            total=order_count,
            page=page,
            step=10
        )

        orders = ServiceOrder.search(domain, order='create_date desc', limit=10, offset=pager['offset'])

        values.update({
            'service_orders': orders,
            'page_name': 'service_orders',
            'pager': pager,
            'default_url': '/my/service-orders',
        })
        return request.render('inmoser_service_order.portal_my_service_orders', values)

    @http.route(['/my/service-order/<int:order_id>'], type='http', auth='public', website=True)
    def portal_service_order_detail(self, order_id, access_token=None, **kw):
        """Display service order detail with enhanced security"""
        try:
            # Buscamos la orden con sudo para permitir acceso via token
            order_sudo = request.env['inmoser.service.order'].sudo().browse(order_id)

            # Verificación de seguridad robusta
            if access_token:
                # Si viene con token, validar contra el campo del modelo
                if not order_sudo.exists() or access_token != order_sudo.portal_token:
                    _logger.warning("Invalid access token for order %s", order_id)
                    raise AccessError(_("El enlace de acceso es inválido o ha expirado."))
                # Validar expiración (lógica que ya tienes en el modelo)
                order_sudo._check_portal_token(access_token)
            else:
                # Si no hay token, el usuario DEBE estar logueado y ser el dueño
                if not request.env.user._is_public():
                    if order_sudo.partner_id != request.env.user.partner_id:
                        _logger.warning("User %s trying to access order %s without permission", 
                                     request.env.user.login, order_id)
                        raise AccessError(_("No tienes permiso para acceder a esta orden."))
                else:
                    _logger.warning("Public access attempt to order %s without token", order_id)
                    raise AccessError(_("Se requiere token de acceso para ver esta orden."))

            return request.render('inmoser_service_order.portal_service_order_detail', {
                'service_order': order_sudo,
                'token': access_token,
                'page_name': 'service_orders',
            })
        except AccessError as e:
            _logger.warning("Access denied to portal: %s", str(e))
            return request.render('website.404')

    @http.route(['/my/service-order/rate'], type='http', auth='user', methods=['POST'], website=True, csrf=True)
    def portal_service_order_rate(self, order_id, access_token=None, customer_satisfaction=None, **kw):
        """Rate a completed service order"""
        try:
            order_sudo = request.env['inmoser.service.order'].sudo().browse(int(order_id))
            if not order_sudo.exists():
                raise AccessError(_("Service Order not found."))

            # Validate token
            order_sudo._check_portal_token(access_token)

            if order_sudo.state != 'done':
                raise AccessError(_("Only completed service orders can be rated."))
            if order_sudo.customer_satisfaction:
                raise AccessError(_("This service order has already been rated."))

            if customer_satisfaction:
                order_sudo.sudo().write({'customer_satisfaction': customer_satisfaction})
                # Redirect to service order detail with access token
                redirect_url = f'/my/service-order/{order_sudo.id}?access_token={access_token}'
                return request.redirect(redirect_url)
            else:
                # If no satisfaction provided, redirect back with error
                redirect_url = f'/my/service-order/{order_sudo.id}?access_token={access_token}&error=no_rating'
                return request.redirect(redirect_url)

        except AccessError as e:
            _logger.warning("Error rating service order: %s", str(e))
            return request.render('website.404')
        except Exception as e:
            _logger.error("Unexpected error rating service order: %s", str(e))
            return request.render('website.404')
