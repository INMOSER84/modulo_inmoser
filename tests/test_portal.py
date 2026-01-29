# -*- coding: utf-8 -*-
from odoo.tests import common, tagged
from odoo.exceptions import AccessError


@tagged('-at_install', 'post_install')
class TestServiceOrderPortal(common.HttpCase):
    
    def setUp(self):
        super(TestServiceOrderPortal, self).setUp()
        
        # Create test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'email': 'test@example.com',
        })
        
        # Create test service type
        self.service_type = self.env['inmoser.service.type'].create({
            'name': 'Test Service Type',
            'code': 'TEST',
            'base_price': 100.0,
        })
        
        # Create test equipment
        self.equipment = self.env['inmoser.service.equipment'].create({
            'name': 'Test Equipment',
            'serial_number': 'TEST-001',
            'partner_id': self.partner.id,
        })
        
        # Create test service order
        self.service_order = self.env['inmoser.service.order'].create({
            'partner_id': self.partner.id,
            'equipment_id': self.equipment.id,
            'service_type_id': self.service_type.id,
            'reported_fault': 'Test fault',
            'state': 'done',
            'work_performed': 'Test work performed',
        })
        
        # Create portal user
        self.portal_user = self.env['res.users'].create({
            'name': 'Portal User',
            'login': 'portal_user',
            'password': 'portal_user',
            'groups_id': [(6, 0, [self.ref('base.group_portal')])],
            'partner_id': self.partner.id,
        })

    def test_portal_access(self):
        """Test portal access to service orders"""
        self.authenticate('portal_user', 'portal_user')
        
        # Test service order list
        response = self.url_open('/my/service-orders')
        self.assertEqual(response.status_code, 200)
        
        # Test service order detail
        response = self.url_open(f'/my/service-order/{self.service_order.id}?access_token={self.service_order.portal_token}')
        self.assertEqual(response.status_code, 200)

    def test_portal_rating(self):
        """Test portal rating of service orders"""
        self.authenticate('portal_user', 'portal_user')
        
        # Test rating submission
        response = self.url_open(
            f'/my/service-order/rate',
            data={
                'order_id': self.service_order.id,
                'access_token': self.service_order.portal_token,
                'customer_satisfaction': 'good',
            },
            method='POST'
        )
        self.assertEqual(response.status_code, 200)
        
        # Check if rating was saved
        self.service_order.refresh()
        self.assertEqual(self.service_order.customer_satisfaction, 'good')

    def test_portal_token_validation(self):
        """Test portal token validation"""
        # Test with invalid token
        response = self.url_open(f'/my/service-order/{self.service_order.id}?access_token=invalid_token')
        self.assertEqual(response.status_code, 404)
        
        # Test without token (not logged in)
        self.env['res.users'].sudo()._session_logout()
        response = self.url_open(f'/my/service-order/{self.service_order.id}')
        self.assertEqual(response.status_code, 404)
        
        # Test with valid token
        response = self.url_open(f'/my/service-order/{self.service_order.id}?access_token={self.service_order.portal_token}')
        self.assertEqual(response.status_code, 200)
