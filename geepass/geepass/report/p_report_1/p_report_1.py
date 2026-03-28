# Copyright (c) 2013, FirstERP and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _

def execute(filters=None):
	columns, data = [], []
	filters.update({"from_date": filters.get("date_range")[0], "to_date": filters.get("date_range")[1]})
	frappe.msgprint(filters)
	columns = get_columns(filters)
	data = get_data(filters)

	return columns, data

def get_columns( filters):
	columns = [{
			'label': _('Sales Order'),
			'fieldname': 'sales_order',
			'fieldtype': 'Link',
			'options': 'Sales Order',
			'width': 120
		},
		{
			'label': _('Sales Order Date'),
			'fieldname': 'so_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('SO Qty'),
			'fieldname': 'so_total_qty',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _('Sales Order Status'),
			'fieldname': 'so_status',
			'fieldtype': 'Data',
			'width': 120
		},
		{
			'label': _('Purchase Order'),
			'fieldname': 'purchase_order',
			'fieldtype': 'Link',
			'options': 'Purchase Order',
			'width': 120
		},
		{
			'label': _('Purchase Order Date'),
			'fieldname': 'po_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('Purchase Order Status'),
			'fieldname': 'po_status',
			'fieldtype': 'Data',
			'width': 120
		},
		{
			'label': _('PO Qty'),
			'fieldname': 'po_total_qty',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _("Purchase Receipt"),
			'fieldname': 'purchase_receipt',
			'fieldtype': 'Data',
			# 'options': 'Purchase Receipt',
			'width': 100
		},
		{
			'label': _('Delivery Note'),
			'fieldname': 'delivery_note',
			'fieldtype': 'Link',
			'options': 'Delivery Note',
			'width': 120
		},
		{
			'label': _('DN Posting Date'),
			'fieldname': 'posting_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('Delivered Qty'),
			'fieldname': 'dn_total_qty',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _('Supplier'),
			'fieldname': 'supplier',
			'fieldtype': 'Link',
			'options': 'Supplier',
			'width': 120
		},
		{
			'label': _('Buyer Name'),
			'fieldname': 'customer',
			'fieldtype': 'Link',
			'options': 'Customer',
			'width': 120
		}
	]
	return columns
	
def get_conditions(filters):
	conditions = ""

	# if filters.get("company"): conditions += " and company=%(company)s"
	# if filters.get("supplier"): conditions += " and supplier = %(supplier)s"
	# if filters.get("customer"): conditions += " and customer = %(customer)s"

	if filters.get("from_date"): conditions += " and transaction_date>=%(from_date)s"
	if filters.get("to_date"): conditions += " and transaction_date<=%(to_date)s"

	# if filters.get("mode_of_payment"): conditions += " and ifnull(mode_of_payment, '') = %(mode_of_payment)s"

	return conditions

def get_data(filters):
	''' get all sales orders in given time slot'''
	# from collections import ChainMap
	conditions = get_conditions(filters)
	sales_orders = frappe.db.sql('''select name as "sales_order" ,
										transaction_date as "so_date",
										total_qty as "so_total_qty",
										status as "so_status"
					 from `tabSales Order`
					 where docstatus =1
					 %s  '''%conditions,filters,as_dict=1)

	data = []
	for so in sales_orders:
		purchase_orders = get_purchase_orders_against_so(so['sales_order'])
		delivery_notes = get_delivery_note_details(so['sales_order'])
		if len(purchase_orders)>1:
			data.append(so)
			for po in purchase_orders:
				str_po =  "'" + po +"'"
				row = frappe._dict(get_po_details(po))
				print(row)
				data.append(row)
		else:
			row = frappe._dict(so)
			if delivery_notes:
				row.update({'dn_total_qty':delivery_notes['dn_total_qty'],
							'delivery_note':delivery_notes['delivery_note'],
							'posting_date':delivery_notes['posting_date']})
			data.append(row)
		
	return data

def get_purchase_orders_against_so(so):
	'''find po linked to items of so '''
	purchase_orders_ = frappe.db.get_all("Sales Order Item",filters={"parent":so},fields=['purchase_order'],group_by='purchase_order')
	purchase_orders = list(set(d['purchase_order'] for d in purchase_orders_))
	return purchase_orders

def get_po_details(po):
	str_po = "'"+po+"'"
	po_details = frappe.db.sql("""select name as 'purchase_order',
							transaction_date as 'po_date',
							status as 'po_status',
							total_qty as 'po_total_qty'
							from `tabPurchase Order`
							where name = %s""",po,as_dict=1)[0]
	po_details.update({'indent':1})
	return po_details

def get_delivery_note_details(so):
	dn = {}
	dn_ =frappe.db.get_all("Delivery Note Item",filters={"against_sales_order":so},fields=['parent'],group_by='parent')
	if dn_:
		dn_detail = frappe.db.sql(""" select name as 'delivery_note', posting_date as 'posting_date',total_qty as 'dn_total_qty' 
									from `tabDelivery Note`
									where name=%s
								""",dn_[0]['parent'],as_dict=1)
		dn = dn_detail[0]
	# return set(d['delivery_note'] for d in dn)
	return dn