// Copyright (c) 2016, FirstERP and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Progress Report 1"] = {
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
		// {
		// 	"fieldname": "item_code",
		// 	"label": __("Item"),
		// 	"fieldtype": "Link",
		// 	"options": "Item",
		// },
		// {
		// 	"fieldname": "item_group",
		// 	"label": __("Item Group"),
		// 	"fieldtype": "Link",
		// 	"options": "Item Group",
		// },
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
		},
		
		// {
		// 	"label": __("With Purchase Receipt"),
		// 	"fieldname": "with_pr",
		// 	"fieldtype": "Check"
		// }

	],
	"formatter": function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		if (data && data.bold) {
			value = value.bold();

		}
		return value;
	}
};
