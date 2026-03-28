// Copyright (c) 2016, FirstERP and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Order Purchase Delivery"] = {
	"filters": [
		{
			"label": __("Date Based On"),
			"fieldname": "date_based_on",
			"fieldtype": "Select",
			"default":"Sales Order",
			"options": ["Sales Order", "Delivery Note","Purchase Order"]
		},

		{
			"fieldname":"date_range",
			"label": __("Date Range"),
			"fieldtype": "DateRange",
			"default": [frappe.datetime.add_months(frappe.datetime.get_today(),-1), frappe.datetime.get_today()],
			"reqd": 1
		},
		{
			"fieldname":"supplier",
			"label": __("Supplier"),
			"fieldtype": "Link",
			"options": "Supplier"
		},
		{
			"fieldname":"customer",
			"label": __("Buyer"),
			"fieldtype": "Link",
			"options": "Customer"
		},
		{
			"fieldname":"sales_order",
			"label": __("Sales Order"),
			"fieldtype": "Link",
			"options": "Sales Order"
		},
		{
			"fieldname":"purchase_order",
			"label": __("Purchase Order"),
			"fieldtype": "Link",
			"options": "Purchase Order"
		}
	]
};
