import frappe
import erpnext
from frappe.model.naming import make_autoname
from frappe.model.mapper import get_mapped_doc
from erpnext.stock.doctype.item.item import get_item_defaults
from frappe.utils import cint, get_datetime, formatdate, flt
from frappe import _


@frappe.whitelist()
def make_delivery_note(source_name, target_doc=None, skip_item_mapping=False):
	def set_missing_values(source, target):
		target.ignore_pricing_rule = 1
		target.run_method("set_missing_values")
		target.run_method("set_po_nos")
		# target.run_method("calculate_taxes_and_totals")

		# if source.company_address:
		# 	target.update({'company_address': source.company_address})
		# else:
		# 	# set company address
		# 	target.update(get_company_address(target.company))

		# if target.company_address:
		# 	target.update(get_fetch_values("Delivery Note", 'company_address', target.company_address))

	def update_item(source, target, source_parent):
		# target.base_amount = (flt(source.qty)) * flt(source.base_rate)
		# target.amount = (flt(source.qty)) * flt(source.rate)
		target.qty = flt(source.qty) 
		target.pr_discount = flt(source.pr_discount) 
		target.po_rate = flt(source.rate) 
		target.purchase_order = source.purchase_order
		target.package = source.package
		target.purchase_receipt = source.parent
		item = get_item_defaults(target.item_code, source_parent.company)
		# item_group = get_item_group_defaults(target.item_code, source_parent.company)

		# if item:
		# 	target.cost_center = frappe.db.get_value("Project", source_parent.project, "cost_center") \
		# 		or item.get("buying_cost_center") \
		# 		or item_group.get("buying_cost_center")

	mapper = {
		"Purchase Receipt": {
			"doctype": "Delivery Note",
			"validation": {
				"docstatus": ["=", 1]
			}
		}
	}

	if not skip_item_mapping:
		mapper["Purchase Receipt Item"] = {
			"doctype": "Delivery Note Item",
			"field_map": {
				"qty":"qty",
				"package":"package",
				"parent": "purchase_receipt_item",
			},
			"postprocess": update_item,
			# "condition": lambda doc: abs(doc.qty) < abs(doc.qty) and doc.delivered_by_supplier!=1
		}

	target_doc = get_mapped_doc("Purchase Receipt", source_name, mapper, target_doc, set_missing_values)

	return target_doc



@frappe.whitelist()
def link_sales_order(delivery_note, sales_order):
	# get sales order items
	so_items = frappe.db.get_list('Sales Order Item',
					filters={
						'parent': sales_order
					},
					fields=['name', 'item_code','parent'],
					)
	
	# get delivery note items
	dn_items = frappe.db.get_list('Delivery Note Item',
					filters={
						'parent': delivery_note
					},
					fields=['name', 'item_code'],
					)
				
	# check item_codes and update so_detail 
	for so in so_items:
		for dn in dn_items:
			if so["item_code"] == dn["item_code"]:

				frappe.db.sql('''update `tabDelivery Note Item`
								set so_detail = %s , against_sales_order = %s
								where name = %s ''', ( so["name"], sales_order,dn["name"]))
				frappe.db.commit()
	frappe.db.commit()
	
	dn_items_1 = frappe.db.get_list('Delivery Note Item',
					filters={
						'parent': delivery_note
					},
					fields=['so_detail','against_sales_order'],
					)
	
	return dn_items_1