# -*- coding: utf-8 -*-
from odoo.tests import common, tagged
from odoo.exceptions import AccessError


@tagged('-at_install', 'post_install')
class TestServiceOrderSecurity(common.TransactionCase):
    
    def setUp(self):
        super(TestServiceOrderSecurity, self).setUp()
        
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
        })
        
        # Create test technician
        self.technician = self.env['hr.employee'].create({
            'name': 'Test Technician',
            'is_technician': True,
            'work_email': 'tech@example.com',
        })
        
        # Create users with different roles
        self.manager_user = self.env['res.users'].create({
            'name': 'Service Manager',
            'login': 'service_manager',
            'password': 'service_manager',
            'groups_id': [(6, 0, [self.ref('inmoser_service_order.group_service_manager')])],
        })
        
        self.technician_user = self.env['res.users'].create({
            'name': 'Technician User',
            'login': 'technician',
            'password': 'technician',
            'groups_id': [(6, 0, [self.ref('inmoser_service_order.group_service_technician')])],
        })
        
        # Link technician user to technician employee
        self.technician.user_id = self.technician_user.id
        
        self.service_user = self.env['res.users'].create({
            'name': 'Service User',
            'login': 'service_user',
            'password': 'service_user',
            'groups_id': [(6, 0, [self.ref('inmoser_service_order.group_service_user')])],
        })
        
        self.portal_user = self.env['res.users'].create({
            'name': 'Portal User',
            'login': 'portal_user',
            'password': 'portal_user',
            'groups_id': [(6, 0, [self.ref('base.group_portal')])],
            'partner_id': self.partner.id,
        })

    def test_manager_access(self):
        """Test manager access to service orders"""
        service_order = self.service_order.with_user(self.manager_user)
        
        # Manager can read, write, create, and unlink
        self.assertTrue(service_order.read())
        service_order.write({'notes': 'Test note'})
        new_order = self.env['inmoser.service.order'].with_user(self.manager_user).create({
            'partner_id': self.partner.id,
            'equipment_id': self.equipment.id,
            'service_type_id': self.service_type.id,
            'reported_fault': 'Test fault',
        })
        new_order.unlink()

    def test_technician_access(self):
        """Test technician access to service orders"""
        # Assign service order to technician
        self.service_order.write({
            'assigned_technician_id': self.technician.id,
            'state': 'assigned',
        })
        
        service_order = self.service_order.with_user(self.technician_user)
        
        # Technician can read and write assigned orders, but not create or unlink
        self.assertTrue(service_order.read())
        service_order.write({'notes': 'Test note'})
        
        # Technician cannot create orders
        with self.assertRaises(AccessError):
            self.env['inmoser.service.order'].with_user(self.technician_user).create({
                'partner_id': self.partner.id,
                'equipment_id': self.equipment.id,
                'service_type_id': self.service_type.id,
                'reported_fault': 'Test fault',
            })
        
        # Technician cannot unlink orders
        with self.assertRaises(AccessError):
            service_order.unlink()
        
        # Technician cannot access orders not assigned to them
        other_order = self.env['inmoser.service.order'].create({
            'partner_id': self.partner.id,
            'equipment_id': self.equipment.id,
            'service_type_id': self.service_type.id,
            'reported_fault': 'Test fault',
        })
        
        with self.assertRaises(AccessError):
            other_order.with_user(self.technician_user).read()

    def test_service_user_access(self):
        """Test service user access to service orders"""
        service_order = self.service_order.with_user(self.service_user)
        
        # Service user can read and create orders, but not write or unlink
        self.assertTrue(service_order.read())
        
        new_order = self.env['inmoser.service.order'].with_user(self.service_user).create({
            'partner_id': self.partner.id,
            'equipment_id': self.equipment.id,
            'service_type_id': self.service_type.id,
            'reported_fault': 'Test fault',
        })
        
        # Service user cannot write orders
        with self.assertRaises(AccessError):
            service_order.write({'notes': 'Test note'})
        
        # Service user cannot unlink orders
        with self.assertRaises(AccessError):
            service_order.unlink()

    def test_portal_access(self):
        """Test portal user access to service orders"""
        service_order = self.service_order.with_user(self.portal_user)
        
        # Portal user can only read orders
        self.assertTrue(service_order.read())
        
        # Portal user cannot write, create, or unlink orders
        with self.assertRaises(AccessError):
            service_order.write({'notes': 'Test note'})
        
        with self.assertRaises(AccessError):
            self.env['inmoser.service.order'].with_user(self.portal_user).create({
                'partner_id': self.partner.id,
                'equipment_id': self.equipment.id,
                'service_type_id': self.service_type.id,
                'reported_fault': 'Test fault',
            })
        
        with self.assertRaises(AccessError):
            service_order.unlink()
        
        # Portal user cannot access orders not belonging to them
        other_partner = self.env['res.partner'].create({'name': 'Other Partner'})
        other_order = self.env['inmoser.service.order'].create({
            'partner_id': other_partner.id,
            'equipment_id': self.equipment.id,
            'service_type_id': self.service_type.id,
            'reported_fault': 'Test fault',
        })
        
        with self.assertRaises(AccessError):
            other_order.with_user(self.portal_user).read()
