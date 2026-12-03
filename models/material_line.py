# -*- coding: utf-8 -*-
from odoo import models, fields, api
from odoo.exceptions import ValidationError

REQUEST_TYPE =[
	('purchase','Purchase Order'),
	('transfer','Internal Transfer'),
]


class MaterialLine(models.Model):
	"""Used for the Material/Product Lines"""
	_name = 'material.line'
	_description = 'Material Line'
	
	product_id = fields.Many2one('product.product',string='Product Name', required=True)
	quantity = fields.Float(string='Quantity', default=1, required=True)
	request_type = fields.Selection(selection=REQUEST_TYPE, string='Request Type', default='purchase', required=True)
	request_id = fields.Many2one('material.request',string='Request ID')
	transfer_from = fields.Many2one('stock.location', string='From')
	transfer_to = fields.Many2one('stock.location', string='To')
	product_tmpl_id = fields.Many2one(string='Product Template ID', related='product_id.product_tmpl_id', ondelete='restrict')
	
	_check_quantity = models.Constraint(
		'CHECK(quantity > 0)', 'Quantity cannot be less than 1.'
	)