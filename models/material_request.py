# -*- coding: utf-8 -*-
from odoo import models, fields, api, _
from odoo.orm.commands import Command

REQUEST_STATUS = [
	('draft','Draft'),
	('request','Request'),
	('approved','Approved'),
	('rejected','Rejected'),
]

class MaterialRequest(models.Model):
	"""Used for submitting Materials/Products acquisition requests"""
	_name = 'material.request'
	_description = 'Material Request'
	
	name = fields.Char(string='Request Name',required=True)
	employee_id = fields.Many2one('hr.employee',string='Employee Name',
								  required=True, default=lambda self: self.env.user.employee_id,readonly=True)
	phone = fields.Char(string='Phone',related="employee_id.phone", readonly=False)
	request_date = fields.Date(string='Request Date', default=fields.Date.context_today,
							   required=True, copy=False)
	approval_date = fields.Date(string='Approval Date', readonly=True, copy=False)
	request_status = fields.Selection(selection=REQUEST_STATUS, default='draft', copy=False)
	accepted = fields.Boolean(default=False)
	purchase_count = fields.Char(string='Purchase Order Count', compute='_compute_purchase_count')
	transfer_count = fields.Char(string='Transfer Count', compute='_compute_transfer_count')
	
	material_line_ids = fields.One2many('material.line','request_id',
										string='Material Lines', copy=True)
	purchase_order_ids = fields.One2many('purchase.order','material_request_id',
										 string='Purchase Orders')
	transfer_ids = fields.One2many('stock.picking','material_request_id', string='Transfer ID')
	
	
	@api.depends('purchase_order_ids')
	def _compute_purchase_count(self):
		"""Compute Purchase Order Count"""
		for record in self:
			record.purchase_count = len(record.purchase_order_ids)
	
	@api.depends('transfer_ids')
	def _compute_transfer_count(self):
		"""Compute Transfer Count"""
		for record in self:
			record.transfer_count = len(record.transfer_ids)
	
	def action_send_request(self):
		"""Action for send request button"""
		self.request_status = 'request'
	
	def action_accept_request_manager(self):
		"""Action for accept request button for manager"""
		self.accepted = True
	
	def action_approve_request_head(self):
		"""Action for approve request button for department head"""
		self.approval_action()
		self.request_status = 'approved'
		self.approval_date = fields.Date.context_today(self)
		
	def action_reject_request_head(self):
		"""Action for rejecting request button for head"""
		self.request_status = 'rejected'
		
	def action_reset_request(self):
		"""Action for resetting the request form by Access Rights"""
		if self.env.user.has_group('material_request.group_material_req_head'):
			for record in self.purchase_order_ids:
				record.button_cancel()
				record.unlink()
			for record in self.transfer_ids:
				record.unlink()
			self.request_status = 'request'
			self.approval_date = None
			
		elif self.env.user.has_group('material_request.group_material_req_manager'):
			self.request_status = 'request'
			self.accepted = False
			
		elif self.env.user.has_group('material_request.group_material_req_user'):
			self.request_status = 'draft'
			self.accepted = False
			
	def approval_action(self):
		"""Create PO / Internal Transfer accordingly"""
		for record in self.material_line_ids:
			if record.request_type == 'purchase':
				vendor= min(record.product_tmpl_id.seller_ids, key= lambda s: s.price, default=False)
				order_lines = [
					Command.create({
						'product_id': record.product_id.id,
						'product_qty' : record.quantity,
					})
				]
				vals_list = {
					'partner_id': vendor.partner_id.id if vendor else self.env.user.partner_id.id,
					'order_line': order_lines,
					'material_request_id': self.id,
				}
				self.purchase_order_ids.create(vals_list)
			else:
				move_ids = [
					Command.create({
						'product_id': record.product_id.id,
						'product_uom_qty': record.quantity,
					})
				]
				picking_type_id = self.env.ref('stock.picking_type_internal')
				vals_list = [{
					'location_id': record.transfer_from.id,
					'location_dest_id': record.transfer_to.id,
					'picking_type_id': picking_type_id.id,
					'material_request_id': self.id,
					'partner_id': self.employee_id.work_contact_id.id,
					'user_id': self.env.user.id,
					'move_ids' : move_ids,
					
				}]
				print(vals_list)
				self.transfer_ids.create(vals_list)

	def action_view_purchase_orders(self):
		"""Action for view purchase orders button"""
		return {
			'name': _('Purchase Orders'),
			'type': 'ir.actions.act_window',
			'res_model': 'purchase.order',
			'view_mode': 'list,form',
			'domain' : [('material_request_id','=',self.id)],
			"context": {'create': False},
		}
	
	def action_view_transfers(self):
		"""Action for view transfers button"""
		return{
			'name': _('Transfers'),
			'type': 'ir.actions.act_window',
			'res_model': 'stock.picking',
			'view_mode': 'list,form',
			'domain': [('material_request_id','=',self.id)],
			'context': {'create': False},
		}
	