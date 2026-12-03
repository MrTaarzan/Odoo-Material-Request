{
	'name': 'Material Request',
	'version': '20.0.1.0.0',
	'depends': ['base','hr','purchase'],
	'summary': 'Used for Material Requests',
	'author': 'Taarzan',
	'category': 'Requisition',
	'license': 'LGPL-3',
	'sequence': 5,
	'application': True,
	'installable': True,
	'description': 'Used to submit request for material aquisition',
	'data': [
		'security/material_request_security.xml',
		'security/ir.access.csv',
		'views/material_request_views.xml',
		'views/material_line_views.xml',
		'views/material_request_menu.xml',
	]
}