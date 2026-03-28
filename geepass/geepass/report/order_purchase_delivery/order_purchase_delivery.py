# Copyright (c) 2013, FirstERP and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _

def execute(filters=None):
	columns, data = [], []
	columns = get_columns( filters)
	filters.update({"from_date": filters.get("date_range")[0], "to_date": filters.get("date_range")[1]})
	so_list = get_so(filters)
	po_list = get_po(filters)
	for po in po_list:
		row = {
			"purchase_order":po.name,
			"sales_order":get_so_po(po.name)
		}
		data.append(row)
	return columns, data

def get_columns( filters):

	columns = []

	columns.extend([

		{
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
			'label': _('Sales Order Status'),
			'fieldname': 'so_status',
			'fieldtype': 'Data',
			'width': 120
		},
		{
			'label': _('Sales Order Qty'),
			'fieldname': 'so_qty',
			'fieldtype': 'Float',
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
			'label': _('DN Posting Date'),
			'fieldname': 'posting_date',
			'fieldtype': 'Date',
			'width': 120
		},
		{
			'label': _('Delivered Qty'),
			'fieldname': 'delivered_qty',
			'fieldtype': 'Float',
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
			'label': _('Received Qty'),
			'fieldname': 'received_qty',
			'fieldtype': 'Float',
			'width': 120
		},
		{
			'label': _("Purchase Receipt"),
			'fieldname': 'purchase_receipt',
			'fieldtype': 'Data',
			# 'options': 'Purchase Receipt',
			'width': 100
		}
	])
	return columns

def get_so(filters):
	conditions, select_statement = "", ""
	if filters.get("date_based_on")=="Sales Order":
		select_statement = "(select `tabSales Order`.transaction_date from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent )"
	return frappe.db.sql("""select 
								`tabSales Order`.name ,
								`tabSales Order`.total_qty,
								`tabSales Order`.transaction_date
							from
								`tabSales Order`
							where docstatus=1
							%s	"""
							% conditions, filters, as_dict=1)


def get_po(filters):
	conditions, select_statement = "", ""
	if filters.get("date_based_on")=="Purchase Order":
		select_statement = "(select `tabPurchase Order`.transaction_date from `tabPurchase Order` where `tabPurchase Order`.name = `tabPurchase Order Item`.parent )"
	return frappe.db.sql("""select 
								`tabPurchase Order`.name ,
								`tabPurchase Order`.total_qty,
								`tabPurchase Order`.transaction_date
							from
								`tabPurchase Order`
							where docstatus=1
							%s	"""
							% conditions, filters, as_dict=1)

def get_dn_against_so():
	pass

def get_purchase_receipts_against_purchase_order(item_list):
	po_pr_map = frappe._dict()
	po_item_rows = list(set([d.name for d in item_list]))

	if po_item_rows:
		purchase_receipts = frappe.db.sql("""
			select parent, purchase_order, item_code
			from `tabPurchase Receipt Item`
			where purchase_order_item in (%s)
			group by purchase_order_item, parent
		""" % (', '.join(['%s']*len(po_item_rows))), tuple(po_item_rows), as_dict=1)

		for pr in purchase_receipts:
			po_pr_map.setdefault(pr.purchase_order, []).append(pr.parent)

	return po_pr_map

def get_purchase_order_item_supplied(po):
	# pos = list(set([d.name for d in po_list]))
	return frappe.get_all("Purchase Order Item", filters=[
							["parent","=",po]
						], fields=["name"])

def get_so_po(po):
	# so_
	so_ = frappe.get_all("Purchase Order Item",filters={"parent":po},fields=["sales_order"])
	if so_:
		return so_[0]['sales_order']


def get_so_dn_po(filters):
	conditions, select_statement = "", ""
	if filters.get("date_based_on")=="Delivery Note":
		select_statement = "(select `tabDelivery Note`.posting_date from `tabDelivery Note` where `tabDelivery Note`.name = `tabDelivery Note Item`.parent )"
	elif filters.get("date_based_on")=="Sales Order":
		select_statement = "(select `tabSales Order`.transaction_date from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent )"
	elif filters.get("date_based_on")=="Purchase Order":
		select_statement = "(select `tabPurchase Order`.transaction_date from `tabPurchase Order` where `tabPurchase Order`.name = `tabDelivery Note Item`.purchase_order )"

	if select_statement:
		if filters.get("from_date"): conditions += " and "+select_statement+">=%(from_date)s"
		if filters.get("to_date"): conditions += " and "+select_statement+"<=%(to_date)s"
	
	if filters.get("supplier"):
		conditions += " and (select `tabSales Order`.supplier from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent ) = %(supplier)s"
	
	if filters.get("customer"):
		conditions += " and (select `tabSales Order`.customer from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent ) = %(customer)s"
	
	if filters.get("sales_order"):
		conditions += " and (select `tabSales Order`.name from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent ) = %(sales_order)s"

	if filters.get("purchase_order"):
		conditions += " and (select `tabPurchase Order`.name from `tabPurchase Order` where `tabPurchase Order`.name = `tabDelivery Note Item`.purchase_order ) = %(purchase_order)s"
	
	return frappe.db.sql("""select 
								
								(select `tabSales Order`.transaction_date from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent )as so_date,
								`tabSales Order Item`.parent as sales_order,
								sum(`tabSales Order Item`.delivered_qty) as delivered_qty,
								`tabDelivery Note Item`.parent as delivery_note,
								(select `tabDelivery Note`.total_qty from `tabDelivery Note` where `tabDelivery Note`.name = `tabDelivery Note Item`.parent ) as delivery_note_qty,
								`tabDelivery Note Item`.purchase_order as purchase_order,
								(select `tabDelivery Note`.posting_date from `tabDelivery Note` where `tabDelivery Note`.name = `tabDelivery Note Item`.parent ) as posting_date,
								(select `tabPurchase Order`.transaction_date from `tabPurchase Order` where `tabPurchase Order`.name = `tabDelivery Note Item`.purchase_order ) as po_date
							from 
								`tabSales Order Item`
							left join 
								`tabDelivery Note Item`
							on 
								`tabSales Order Item`.name = `tabDelivery Note Item`.so_detail
							where 
								`tabSales Order Item`.docstatus = 1 
							and 
								`tabDelivery Note Item`.docstatus =1 
							%s 
							group by `tabSales Order Item`.parent"""
							% conditions, filters, as_dict=1)

def get_data(filters):
	conditions, select_statement = "", ""
	if filters.get("date_based_on")=="Sales Order":
		select_statement = "(select `tabSales Order`.transaction_date from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent )"
	elif filters.get("date_based_on")=="Purchase Order":
		select_statement = "(select `tabPurchase Order`.transaction_date from `tabPurchase Order` where `tabPurchase Order`.name = `tabDelivery Note Item`.purchase_order )"

	if select_statement:
		if filters.get("from_date"): conditions += " and "+select_statement+">=%(from_date)s"
		if filters.get("to_date"): conditions += " and "+select_statement+"<=%(to_date)s"

	frappe.db.sql("""select  
							`tabSales Order Item`.name,
							`tabSales Order Item`.parent as sales_order,
							`tabSales Order Item`.purchase_order as purchase_order_from_so_item,
							`tabPurchase Order Item`.name,
							`tabPurchase Order Item`.parent as purchase_order_from_po_item,
							`tabPurchase Order Item`.sales_order
					from `tabSales Order Item`
					left OUTER JOIN `tabPurchase Order Item` ON `tabSales Order Item`.parent=`tabPurchase Order Item`.sales_order
					where 
						`tabSales Order Item`.parent like 'SAL-NR-000%'
					and 
						(select `tabSales Order`.transaction_date from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent ) between "2020-01-01" and "2020-01-01"
					group by `tabSales Order Item`.parent

					union

					select  
							`tabSales Order Item`.name,
							`tabSales Order Item`.parent as sales_order,
							`tabSales Order Item`.purchase_order as purchase_order_from_so_item,
							`tabPurchase Order Item`.name,
							`tabPurchase Order Item`.parent as purchase_order_from_po_item,
							`tabPurchase Order Item`.sales_order
					from `tabSales Order Item`
					right OUTER JOIN `tabPurchase Order Item` ON `tabSales Order Item`.parent=`tabPurchase Order Item`.sales_order
					where 
						`tabSales Order Item`.parent like 'SAL-NR-000%'
					and 
						(select `tabSales Order`.transaction_date from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent ) between "2020-01-01" and "2020-01-01"
					
					group by `tabSales Order Item`.parent
					%s"""
					% conditions, filters,as_dict=1)