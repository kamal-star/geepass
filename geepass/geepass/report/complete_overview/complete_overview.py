# Copyright (c) 2013, FirstERP and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _
from frappe.utils import datetime
import pandas as pd

def execute(filters=None):
	columns, data, data_ = [], [], []
	columns = get_columns()
	data_ = get_data(filters)
	for d in data_:
		# if d.get('sales_order') and not d.get('so_total_qty'):
		# 	d.update(update_so_details(d.get('sales_order')))
		# if d.get('purchase_order') and not d.get('po_total_qty'):
		# 	d.update(update_po_details(d.get('purchase_order')))
		# if d.get('purchase_receipt') and not d.get('pr_total_qty'):
		# 	d.update(update_pr_details(d.get('purchase_receipt')))
		# if d.get('sales_invoice') and not d.get('si_total_qty'):
		# 	d.update(update_si_details(d.get('sales_invoice')))
		# if d.get('delivery_note') and not d.get('dn_total_qty'):
		# 	d.update(update_dn_details(d.get('delivery_note')))
		data.append(d)
	return columns, data

def get_conditions(filters):
	conditions = ""

	# if filters.get("company"): conditions += " and company=%(company)s"
	if filters.get("supplier"): conditions += " and supplier = %(supplier)s"
	if filters.get("customer"): conditions += " and customer = %(customer)s"
	if filters.get("sales_order"): conditions += " and name = %(sales_order)s"
	if filters.get("from_date"): conditions += " and transaction_date>=%(from_date)s"
	if filters.get("to_date"): conditions += " and transaction_date<=%(to_date)s"

	# if filters.get("sales_order"): conditions += " and ifnull(mode_of_payment, '') = %(mode_of_payment)s"

	return conditions

def get_columns():
	columns = [
		{
			'label': _('Company'),
			'fieldname': 'company',
			'fieldtype': 'Link',
			'options': 'Company',
			'width': 120
		},
		{
			'label': _('Sales Order'),
			'fieldname': 'sales_order',
			'fieldtype': 'Link',
			'options': 'Sales Order',
			'width': 120
		},
		{
			'label': _('SO Qty'),
			'fieldname': 'so_total_qty',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _('Sales Order Date'),
			'fieldname': 'so_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('SO % Delivered Qty'),
			'fieldname': 'so_per_deli',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _('Buyer Name'),
			'fieldname': 'customer',
			'fieldtype': 'Link',
			'options': 'Customer',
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
			'label': _('PO Qty'),
			'fieldname': 'po_total_qty',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _('Purchase Order Date'),
			'fieldname': 'po_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('Purchase % Received'),
			'fieldname': 'po_per_received',
			'fieldtype': 'percent',
			'width': 120
		},
		{
			'label': _('Supplier'),
			'fieldname': 'supplier',
			'fieldtype': 'Link',
			'options': 'Supplier',
			'width': 120
		},
		# {
		# 	'label': _('Purchase Order Status'),
		# 	'fieldname': 'po_status',
		# 	'fieldtype': 'Data',
		# 	'width': 120
		# },
		{
			'label': _("Purchase Receipt"),
			'fieldname': 'purchase_receipt',
			'fieldtype': 'Link',
			'options': 'Purchase Receipt',
			'width': 100
		},
		{
			'label': _('PR Qty'),
			'fieldname': 'pr_total_qty',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _('Purchase Receipt Date'),
			'fieldname': 'pr_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('Delivery Note'),
			'fieldname': 'delivery_note',
			'fieldtype': 'Link',
			'options': 'Delivery Note',
			'width': 120
		},
		{
			'label': _('Delivered Qty'),
			'fieldname': 'dn_total_qty',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _('Delivery Note Date'),
			'fieldname': 'dn_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('Sales Invoice'),
			'fieldname': 'sales_invoice',
			'fieldtype': 'Link',
			'options': 'Sales Invoice',
			'width': 120
		},
		{
			'label': _('Sales Invoice Date'),
			'fieldname': 'si_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('Sales Invoice Qty'),
			'fieldname': 'si_qty',
			'fieldtype': 'Float',
			'width': 120
		},
	]
	return columns

def get_data(filters):
	so_conditions = ''
	si_conditions = ''
	pr_conditions = ''
	dn_conditions = ''
	if filters.get("from_date"): 
		so_conditions += " and `tabSales Order`.transaction_date>=%(from_date)s"
		# si_conditions += " and `tabSales Invoice`.posting_date>=%(from_date)s"
		# dn_conditions += " and `tabDelivery Note`.posting_date>=%(from_date)s"
		# pr_conditions += " and `tabPurchase Receipt`.posting_date>=%(from_date)s"
	if filters.get("to_date"):
		so_conditions += " and `tabSales Order`.transaction_date<=%(to_date)s"
		# si_conditions += " and `tabSales Invoice`.posting_date>=%(to_date)s"
		# dn_conditions += " and `tabDelivery Note`.posting_date>=%(to_date)s"
		# pr_conditions += " and `tabPurchase Receipt`.posting_date>=%(to_date)s"
	po_conditions = ''
	if filters.get("from_date"): 
		po_conditions += " and `tabPurchase Order`.transaction_date>=%(from_date)s"
	if filters.get("to_date"):
		po_conditions += " and `tabPurchase Order`.transaction_date<=%(to_date)s"

	if filters.get("company"):
		so_conditions += " and `tabSales Order`.company=%(company)s"
		si_conditions += " and `tabSales Invoice`.company=%(company)s"
		po_conditions += " and `tabPurchase Order`.company=%(company)s"
		pr_conditions += " and `tabPurchase Receipt`.company=%(company)s"
		dn_conditions += " and `tabDelivery Note`.company=%(company)s"
	sales_orders = frappe.db.sql('''
									select 
										`tabSales Order Item`.purchase_order,
										`tabSales Order`.name as sales_order,
										`tabSales Order`.total_qty as so_total_qty,
										`tabSales Order`.transaction_date as so_date,
										`tabSales Order`.per_delivered as so_per_deli,
										`tabSales Order`.customer as customer,
										`tabSales Order`.company as company
									from `tabSales Order Item`
									left join `tabSales Order`
									on `tabSales Order Item`.parent = `tabSales Order`.name
									where `tabSales Order`.docstatus =1 and `tabSales Order Item`.purchase_order is not null and `tabSales Order Item`.purchase_order != '' %s
									group by `tabSales Order Item`.parent, `tabSales Order Item`.purchase_order
									order by `tabSales Order Item`.parent
									
									'''%so_conditions,filters,as_dict=1)
	sales_invoices = frappe.db.sql(''' 
									select `tabSales Invoice Item`.parent as sales_invoice,
										`tabSales Invoice Item`.`sales_order` as sales_order,
										`tabSales Invoice`.total_qty as si_qty,
										`tabSales Invoice`.company as company
									from `tabSales Invoice Item`
									left join `tabSales Invoice`
									on `tabSales Invoice Item`.parent = `tabSales Invoice`.name 
									where `tabSales Invoice Item`.sales_order is not NULL and `tabSales Invoice Item`.sales_order != ''
									and `tabSales Invoice`.docstatus =1
									%s
									group by `tabSales Invoice Item`.parent, `tabSales Invoice Item`.sales_order
									order by `tabSales Invoice Item`.sales_order
									
								'''%si_conditions,filters,as_dict=1)
	delivery_notes = frappe.db.sql(''' 
									select `tabDelivery Note Item`.parent as delivery_note,
											`tabDelivery Note Item`.purchase_order as purchase_order,
											`tabDelivery Note Item`.against_sales_invoice as sales_invoice,
											`tabDelivery Note Item`.against_sales_order as sales_order,
											`tabDelivery Note`.posting_date as dn_date,
											`tabDelivery Note`.company as company
									from `tabDelivery Note Item`
									left join `tabDelivery Note`
									on `tabDelivery Note Item`.parent = `tabDelivery Note`.name
									where `tabDelivery Note`.docstatus = 1
									%s
									group by `tabDelivery Note`.name
									'''%dn_conditions,filters,as_dict=1)
	purchase_orders = frappe.db.sql(''' 
									select `tabPurchase Order`.name as purchase_order,
										`tabPurchase Order`.total_qty as po_total_qty,
										`tabPurchase Order`.transaction_date as po_date,
										`tabPurchase Order`.per_received as po_per_received,
										`tabPurchase Order`.supplier as suppliers,
										`tabPurchase Order`.company as company
									from `tabPurchase Order`
									where docstatus=1 %s
										'''%po_conditions,filters,as_dict=1)
	purchase_receipts = frappe.db.sql(''' 
										select `tabPurchase Receipt Item`.parent as purchase_receipt,
											`tabPurchase Receipt Item`.purchase_order as purchase_order,
											`tabPurchase Receipt`.total_qty as pr_total_qty,
											`tabPurchase Receipt`.transaction_date as pr_date,
											`tabPurchase Receipt`.company as company
										from `tabPurchase Receipt Item`
										left join `tabPurchase Receipt`
										on `tabPurchase Receipt Item`.parent = `tabPurchase Receipt`.name
										where `tabPurchase Receipt Item`.purchase_order is not NULL and `tabPurchase Receipt Item`.purchase_order != ''
										and `tabPurchase Receipt`.docstatus = 1
										%s
										group by `tabPurchase Receipt Item`.parent , `tabPurchase Receipt Item`.purchase_order
										order by `tabPurchase Receipt Item`.purchase_order
										'''%pr_conditions,filters,as_dict=1)
	
	sales_orders_df = pd.DataFrame([dict(row) for row in sales_orders])
	delivery_notes_df = pd.DataFrame([dict(row) for row in delivery_notes])
	sales_invoices_df = pd.DataFrame([dict(row) for row in sales_invoices])
	purchase_orders_df = pd.DataFrame([dict(row) for row in purchase_orders])
	purchase_receipts_df = pd.DataFrame([dict(row) for row in purchase_receipts])
	if not sales_orders_df.empty and not sales_invoices_df.empty:
		so_si_outer = pd.merge(sales_orders_df, sales_invoices_df, on=['sales_order','company'], how='outer')
	elif sales_invoices_df.empty:
		so_si_outer = sales_orders_df
	if not sales_orders_df.empty and not purchase_orders_df.empty:
		so_po_outer = pd.merge(so_si_outer, purchase_orders_df, on=['purchase_order','company'], how='outer')
		if not purchase_receipts_df.empty:
			df_outer  = pd.merge(so_po_outer, purchase_receipts_df, on=['purchase_order','company'], how='outer')
		else:
			df_outer = so_po_outer
	elif sales_orders_df.empty:
		df_outer = purchase_orders_df
	elif purchase_orders_df.empty:
		df_outer = sales_orders_df
		
	delivery_notes_df.fillna('', inplace=True)
	if not delivery_notes_df.empty:
		cols = ['company']
		if 'sales_invoice' in delivery_notes_df.columns and 'sales_invoice' in df_outer.columns:
			cols.append('sales_invoice')
		if 'sales_order' in delivery_notes_df.columns and 'sales_invoice' in df_outer.columns:
			cols.append('sales_order')
		final_outer = pd.merge(df_outer, delivery_notes_df, on=cols, how='outer')
	else:
		final_outer = df_outer
	final_outer.fillna('', inplace=True)
	if not final_outer.empty:
		return final_outer.to_dict('records')
	else:
		return [{}]

def update_so_details(so):
	return frappe.db.get_all("Sales Order",{'name':so},['total_qty as so_total_qty','transaction_date as so_date','per_delivered as so_per_deli'])[0]

def update_po_details(po):
	return frappe.db.get_all("Purchase Order",{'name':po},['total_qty as po_total_qty','transaction_date as po_date','per_received as po_per_received'])[0]

def update_pr_details(pr):
	return frappe.db.get_all("Purchase Receipt",{'name':pr},['total_qty as pr_total_qty','posting_date as pr_date'])[0]

def update_dn_details(dn):
	return frappe.db.get_all("Delivery Note",{'name':dn},['total_qty as dn_total_qty','posting_date as dn_date'])[0]

def update_si_details(si):
	return frappe.db.get_all("Sales Invoice",{'name':si},['total_qty as si_qty','posting_date as si_date'])[0]
# so_si_outer = pd.merge(sales_orders_df, sales_invoices_df, on=['company','sales_order'], how='outer')
# po_pr_outer = pd.merge(purchase_orders_df, purchase_receipts_df, on=['company','purchase_order'], how='outer')
# so_si_po_pr_outer = pd.merge(so_si_outer, po_pr_outer, on=['company','purchase_order'], how='outer')
# so_si_po_pr_dn_outer = pd.merge(so_si_po_pr_outer, delivery_notes_df, on=['company','purchase_order','sales_invoice','sales_order'], how='outer')