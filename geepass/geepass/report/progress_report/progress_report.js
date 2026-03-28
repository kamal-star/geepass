// Copyright (c) 2016, FirstERP and contributors
// For license information, please see license.txt
/* eslint-disable */

frappe.query_reports["Progress Report"] = {
	"filters": [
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
			"options": "Sales Order",
			"get_query": function() {
				var customer = frappe.query_report.get_filter_value('customer');
				return {
					"doctype": "Sales Order",
					"filters": {
						"customer": customer,
						"docstatus":1,
					}
				}
			}
		},
		
	],
	"formatter": function(value, row, column, data, default_formatter) {
		value = default_formatter(value, row, column, data);
		// if (data && data.bold) {
		// 	value = value.bold();

		// }
		// return value;
		if (column.fieldname == "supplier" && data && data.sales_order) {
			value = "<span style='color:red'>" + value + "</span>";
		}
		else  {
			value = "<span style='color:green'>" + value + "</span>";
		}
		return value
	},
};
