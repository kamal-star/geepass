# Copyright (c) 2013, FirstERP and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import _

def execute(filters=None):
	columns, data = [], []
	columns = get_columns( filters)
	filters.update({"from_date": filters.get("date_range")[0], "to_date": filters.get("date_range")[1]})
	data_ = get_so_dn_po(filters)
	pos = get_po(filters)
	item_list = get_purchase_order_item_supplied(pos)
	po_pr_map,po_item_qty = get_purchase_receipts_against_purchase_order(item_list)
	for d in data_:
		purchase_receipt = None
		# if d.purchase_receipt:
		# 	purchase_receipt = d.purchase_receipt
		# elif d.po_detail:
		purchase_receipt = ", ".join(po_pr_map.get(d.purchase_order, []))
		row = {
				'item_code': d.item_code,
				'item_name': d.item_name,
				'item_group': d.item_group,
				'qty': d.qty,
				'amount':d.amount,
				'posting_date': d.posting_date,
				'sales_order':d.sales_order,
				'delivery_note':d.delivery_note,
				'delivered_qty':d.delivered_qty,
				'so_date':d.so_date,
				'so_qty': d.so_qty,
				'dn_total_qty':d.dn_total_qty,
				'purchase_order': d.purchase_order,
				'purchase_receipt': purchase_receipt,
			}
		if d.sales_order:
			so,supplier, buyer,currency, so_status = get_so_details(d.sales_order)
			row.update({
				'supplier':supplier,
				'customer':buyer,
				'currency':currency,
				'so_status':so_status,
			})
		if d.purchase_order:
			po_status,po_date,po_total_qty = get_po_details(d.purchase_order)
			row.update({
				'po_status':po_status,
				'po_date':po_date,
				'received_qty':po_item_qty.get(d.purchase_order+"-",d.item_code),
				'po_total_qty':po_total_qty
			})
		data.append(row)
	return columns, data

def get_so_details(so):
	return frappe.get_all("Sales Order",filters={"name":so},fields=["name","supplier","customer","currency","status"],as_list=1)[0]

def get_po_details(po):
	return frappe.get_all("Purchase Order",filters={"name":po},fields=['status','transaction_date','total_qty'],as_list=1)[0]

def execute_(filters=None):
	columns, data = [], []
	columns = get_columns( filters)
	prs = get_pr(filters)
	item_list = get_purchase_receipt_items(prs)
	po_pr_map = get_purchase_orders_for_purchase_receipts(item_list)

	for d in item_list:
		# purchase_order = None
		# if d.purchase_order:
		# 	purchase_order = d.purchase_order
		# elif d.po_detail:
		purchase_order = ", ".join(po_pr_map.get(d.parent, []))
		row = {
				'item_code': d.item_code,
				'item_name': d.item_name,
				'item_group': d.item_group,
				'description': d.description,
				'purchase_receipt': d.parent,
				'posting_date': d.posting_date,
				'supplier': d.supplier,
				'supplier_name': d.supplier_name,
				'purchase_order': purchase_order,
			}
		data.append(row)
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

	if filters.get("company"): conditions += " and company=%(company)s"
	if filters.get("supplier"): conditions += " and supplier = %(supplier)s"
	if filters.get("customer"): conditions += " and customer = %(customer)s"

	if filters.get("from_date"): conditions += " and transaction_date>=%(from_date)s"
	if filters.get("to_date"): conditions += " and transaction_date<=%(to_date)s"

	if filters.get("mode_of_payment"): conditions += " and ifnull(mode_of_payment, '') = %(mode_of_payment)s"

	return conditions

def get_po(filters):
	# if additional_query_columns:
	# 	additional_query_columns = ', ' + ', '.join(additional_query_columns)

	conditions = get_conditions(filters)
	return frappe.db.sql('''
		select
			name, transaction_date, supplier,
			base_net_total, base_grand_total
		from `tabPurchase Order`
		where docstatus = 1 %s
		order by transaction_date desc, name desc'''% conditions, filters, as_dict=1)

def get_pr(filters):
	conditions = get_conditions(filters)
	return frappe.db.sql('''
		select
			name, transaction_date, supplier,
			base_net_total, base_grand_total
		from `tabPurchase Receipt`
		where docstatus = 1 %s
		order by posting_date desc, name desc'''% conditions, filters, as_dict=1)

def get_purchase_order_item_supplied(po_list):
	pos = list(set([d.name for d in po_list]))
	return frappe.get_all("Purchase Order Item", filters=[
							["parent","IN",pos]
						], fields=["parent","name","item_code", "item_name", "qty", "received_qty"])

def get_purchase_receipt_items(pr_list):
	prs = list(set([d.name for d in pr_list]))
	return frappe.get_all("Purchase Receipt Item", filters=[
							["parent","IN",prs]
						], fields=["parent","name","item_code", "item_name", "qty", "received_qty"])

def get_purchase_receipts_against_purchase_order(item_list):
	po_pr_map = frappe._dict()
	po_item_qty = frappe._dict()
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

	for item in item_list:
		po_item_qty.setdefault(item.parent+"-"+item.item_code,item.received_qty)

	return po_pr_map,po_item_qty

def get_purchase_orders_for_purchase_receipts(item_list):
	pr_po_map = frappe._dict()
	pr_item_rows = list(set([d.name for d in item_list]))

	if pr_item_rows:
		purchase_order = frappe.db.sql("""
			select parent, purchase_order
			from `tabPurchase Receipt Item`
			where purchase_order_item in (%s)
			group by purchase_order_item, parent
		""" % (', '.join(['%s']*len(pr_item_rows))), tuple(pr_item_rows), as_dict=1)

		for pr in purchase_order:
			pr_po_map.setdefault(pr.purchase_order, []).append(pr.parent)

	return pr_po_map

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
	
	if filters.get("item_code"):
		conditions += " and `tabSales Order Item`.item_code =%(item_code)s"

	if filters.get("item_group"):
		conditions += " and `tabSales Order Item`.item_group =%(item_group)s"
	
	if filters.get("supplier"):
		conditions += " and (select `tabSales Order`.supplier from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent ) = %(supplier)s"
	
	if filters.get("customer"):
		conditions += " and (select `tabSales Order`.customer from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent ) = %(customer)s"
	
	if filters.get("sales_order"):
		conditions += " and (select `tabSales Order`.name from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent ) = %(sales_order)s"

	if filters.get("purchase_order"):
		conditions += " and (select `tabPurchase Order`.name from `tabPurchase Order` where `tabPurchase Order`.name = `tabDelivery Note Item`.purchase_order ) = %(purchase_order)s"
	
	return frappe.db.sql("""select 
								`tabSales Order Item`.name as sales_order_item,
								(select `tabSales Order`.transaction_date from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent )as so_date,
								(select `tabSales Order`.total_qty from `tabSales Order` where `tabSales Order`.name = `tabSales Order Item`.parent )as so_qty,
								`tabSales Order Item`.item_code ,`tabSales Order Item`.item_name ,`tabSales Order Item`.item_group ,
								`tabSales Order Item`.qty,`tabSales Order Item`.amount,
								`tabSales Order Item`.parent as sales_order,
								`tabSales Order Item`.delivered_qty ,
								`tabDelivery Note Item`.parent as delivery_note,
								`tabDelivery Note Item`.purchase_order as purchase_order,
								(select `tabDelivery Note`.posting_date from `tabDelivery Note` where `tabDelivery Note`.name = `tabDelivery Note Item`.parent ) as posting_date,
								(select `tabDelivery Note`.total_qty from `tabDelivery Note` where `tabDelivery Note`.name = `tabDelivery Note Item`.parent ) as dn_total_qty,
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
							Group By `tabSales Order Item`.parent"""
							% conditions, filters, as_dict=1)