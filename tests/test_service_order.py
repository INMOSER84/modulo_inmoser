# -*- coding: utf-8 -*-
from odoo.tests import common, tagged


@tagged('-at_install', 'post_install')
class TestServiceOrder(common.TransactionCase):

    def setUp(self):
        super(TestServiceOrder, self).setUp()
        
        # Create test partner
        self.partner = self.env['res.partner'].create({
            'name': 'Test Customer',
            'email': 'test@example.com',
            'phone': '123456789',
        })
        
        # Create test service type
        self.service_type = self.env['inmoser.service.type'].create({
            'name': 'Test Service Type',
            'code': 'TEST',
            'base_price': 100.0,
            'hourly_rate': 50.0,
            'estimated_duration': 2.0,
        })
        
        # Create test equipment
        self.equipment = self.env['inmoser.service.equipment'].create({
            'name': 'Test Equipment',
            'serial_number': 'TEST-001',
            'partner_id': self.partner.id,
        })
        
        # Create test technician
        self.technician = self.env['hr.employee'].create({
            'name': 'Test Technician',
            'is_technician': True,
            'work_email': 'tech@example.com',
        })
        
        # Create test service order
        self.service_order = self.env['inmoser.service.order'].create({
            'partner_id': self.partner.id,
            'equipment_id': self.equipment.id,
            'service_type_id': self.service_type.id,
            'reported_fault': 'Test fault',
        })

    def test_service_order_creation(self):
        """Test service order creation"""
        self.assertEqual(self.service_order.state, 'draft')
        self.assertTrue(self.service_order.name)
        self.assertEqual(self.service_order.partner_id, self.partner)
        self.assertEqual(self.service_order.equipment_id, self.equipment)
        self.assertEqual(self.service_order.service_type_id, self.service_type)

    def test_service_order_confirm(self):
        """Test service order confirmation"""
        self.service_order.action_confirm()
        self.assertEqual(self.service_order.state, 'confirmed')

    def test_service_order_assign(self):
        """Test service order assignment"""
        self.service_order.action_confirm()
        self.service_order.assigned_technician_id = self.technician.id
        self.service_order.action_assign()
        self.assertEqual(self.service_order.state, 'assigned')
        self.assertEqual(self.service_order.assigned_technician_id, self.technician)

    def test_service_order_start(self):
        """Test service order start"""
        self.service_order.action_confirm()
        self.service_order.assigned_technician_id = self.technician.id
        self.service_order.action_assign()
        self.service_order.action_start()
        self.assertEqual(self.service_order.state, 'in_progress')
        self.assertTrue(self.service_order.start_date)

    def test_service_order_done(self):
        """Test service order completion"""
        self.service_order.action_confirm()
        self.service_order.assigned_technician_id = self.technician.id
        self.service_order.action_assign()
        self.service_order.action_start()
        self.service_order.work_performed = 'Test work performed'
        self.service_order.action_done()
        self.assertEqual(self.service_order.state, 'done')
        self.assertTrue(self.service_order.end_date)
        self.assertTrue(self.service_order.work_performed)

    def test_service_order_cancel(self):
        """Test service order cancellation"""
        self.service_order.action_cancel()
        self.assertEqual(self.service_order.state, 'cancelled')

    def test_equipment_qr_code(self):
        """Test equipment QR code generation"""
        self.equipment.action_generate_qr()
        self.assertTrue(self.equipment.qr_code)

    def test_technician_code(self):
        """Test technician code generation"""
        self.assertTrue(self.technician.technician_code)
        self.assertTrue(self.technician.technician_code.startswith('TECH-'))
