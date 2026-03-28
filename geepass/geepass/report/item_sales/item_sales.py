# Copyright (c) 2013, FirstERP and contributors
# For license information, please see license.txt

from __future__ import unicode_literals
import frappe
from frappe import msgprint, _


def execute(filters=None):
	columns, data, result= [], [], []
	columns = get_columns()
	data = get_data(filters)

	for d in data:
		row = {
			'name':d.name,
			'transaction_date': d.transaction_date,
			'item_code': d.item_code,
			'item_name': d.item_name,
			'item_group': d.item_group,
			'qty': d.qty,
			'uom': d.uom,
			'delivered_qty': d.delivered_qty,
			'pending_qty': d.pending_qty,
			'base_rate': d.base_rate,
			'base_amount': d.base_amount,
			'customer': d.customer,
			'customer_group': d.customer_group,
			'buyer_group' : d.buyer_group,
			'margin_amount' : d.margin_amount,
			'freight_and_transport_charges' : d.freight_and_transport_charges,
			'packing_material' : d.packing_material,
			'certification_expenses' : d.certification_expenses,
			'billed_amt' : d.billed_amt,
			'company' : d.company


		}
		result.append(row)

	return columns, result


def get_columns():
	columns = [
        {
            'label': _("Sales Order"),
            'fieldname': 'name',
            'fieldtype': 'Link',
            'options': 'Sales Order',
            'width': 120
        },
        {
            'label': _("Date"),
            'fieldname': 'transaction_date',
            'fieldtype': 'Date',
            'width': 80
        },
        {
            'label': _("Item"),
            'fieldname': 'item_code',
            'fieldtype': 'Link',
            'options': 'Item',
            'width': 100
        },
        {
            'label': _("Item Name"),
            'fieldname': 'item_name',
            'fieldtype': 'Data',
            'width': 130
        },
        {
            'label': _("Item Group"),
            'fieldname': 'item_group',
            'fieldtype': 'Link',
            'options': 'Item Group',
            'width': 80
        },
        {
            'label': _("Qty"),
            'fieldname': 'qty',
            'fieldtype': 'Float',
            'width': 80
        },
        {
            'label': _("UOM"),
            'fieldname': 'uom',
            'fieldtype': 'Link',
            'options': 'UOM',
            'width': 80
        },
        {
            'label': _("Delivered Qty"),
            'fieldname': 'delivered_qty',
            'fieldtype': 'Float',
            'width': 80
        },
        {
            'label': _("Pending Qty"),
            'fieldname': 'pending_qty',
            'fieldtype': 'Float',
            'width': 80
        },
        {
            'label': _("Rate"),
            'fieldname': 'base_rate',
            'fieldtype': 'Currency',
            'width': 80
        },
        {
            'label': _("Amount"),
            'fieldname': 'base_amount',
            'fieldtype': 'Currency',
            'width': 100
        },
        {
            'label': _("Customer"),
            'fieldname': 'customer',
            'fieldtype': 'Link',
            'options': 'Customer',
            'width': 150
        },
        {
            'label': _("Group"),
            'fieldname': 'customer_group',
            'fieldtype': 'Link',
            'options': 'Customer Group',
            'width': 80
        },
        {
            'label': _("Buyer Group"),
            'fieldname': 'buyer_group',
            'fieldtype': 'Link',
			'options': 'Buyer Group',
            'width': 80
        },
        {
            'label': _("Margin Amount"),
            'fieldname': 'margin_amount',
            'fieldtype': 'Currency',
            'width': 80
        },
        {
            'label': _("Freight and Transport charges"),
            'fieldname': 'freight_and_transport_charges',
            'fieldtype': 'Currency',
            'width': 80
        },
        {
            'label': _("Packing Material"),
            'fieldname': 'packing_material',
            'fieldtype': 'Currency',
            'width': 80
        },
        {
            'label': _("Certification Expenses"),
            'fieldname': 'certification_expenses',
            'fieldtype': 'Currency',
            'width': 80
        },
        {
            'label': _("Billed Amount"),
            'fieldname': 'billed_amt',
            'fieldtype': 'Currency',
            'width': 100
        },
        {
            'label': _("Company"),
            'fieldname': 'company',
            'fieldtype': 'Link',
			'options': 'Company',
            'width': 80
        },


	]
	return columns

def get_conditions(filters):
    conditions = ""
    if filters.get('from_date'):
        conditions += "AND so.transaction_date >= '%s'" %filters.from_date
    if filters.get('to_date'):
        conditions += "AND so.transaction_date <= '%s'" %filters.to_date
    if filters.get('item_group'):
        conditions += "AND so_item.item_group = '%s'" %filters.item_group
    return conditions


def get_data(filters):
    conditions = get_conditions(filters)
    # from_date = filters.get("from_date")
    # to_date = filters.get("to_date")
    return frappe.db.sql('''
            select
                so.name ,
                so_item.item_code ,
                so_item.item_name ,
                so_item.item_group ,
                so_item.qty ,
                so_item.uom ,
                so_item.delivered_qty ,
                (so_item.qty - so_item.delivered_qty) as pending_qty ,
                so_item.base_rate ,
                so_item.base_amount ,
                so.transaction_date ,
                so.customer ,
                cu.customer_group,
			    cu.buyer_group ,
				so.margin_amount ,
    			so.freight_and_transport_charges ,
    			so.packing_material ,
    			so.certification_expenses ,
				so_item.billed_amt ,
		        so.company

            from
                `tabSales Order` so, `tabSales Order Item` so_item, `tabCustomer` cu
            where
                so.name = so_item.parent and so.customer=cu.name
                and so.docstatus = 1
                %s

    ''' %conditions,as_dict=1)
