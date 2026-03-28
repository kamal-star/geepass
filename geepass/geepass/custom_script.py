import frappe
from frappe import _
from erpnext.stock.doctype.item.item import get_item_defaults
from erpnext.setup.doctype.item_group.item_group import get_item_group_defaults
from frappe.utils import cstr, flt, getdate, comma_and, cint, nowdate, add_days
from frappe.model.utils import get_fetch_values
from frappe.contacts.doctype.address.address import get_company_address
from frappe.model.mapper import get_mapped_doc
from erpnext.stock.get_item_details import get_valuation_rate

@frappe.whitelist()
def make_delivery_note(source_name, target_doc=None):
	def set_missing_values(source, target):
		target.ignore_pricing_rule = 1
		target.run_method("set_missing_values")
		target.run_method("set_po_nos")
		target.run_method("calculate_taxes_and_totals")

		# set company address
		target.update(get_company_address(target.company))
		if target.company_address:
			target.update(get_fetch_values("Delivery Note", 'company_address', target.company_address))

	def update_item(source, target, source_parent):
		target.base_amount = (flt(source.qty) - flt(source.delivered_qty)) * flt(source.base_rate)
		target.amount = (flt(source.qty) - flt(source.delivered_qty)) * flt(source.rate)
		target.qty = flt(source.qty) - flt(source.delivered_qty)

		item = get_item_defaults(target.item_code, source_parent.company)
		item_group = get_item_group_defaults(target.item_code, source_parent.company)

		if item:
			target.cost_center = frappe.db.get_value("Project", source_parent.project, "cost_center") \
				or item.get("buying_cost_center") \
				or item_group.get("buying_cost_center")

	target_doc = get_mapped_doc("Purchase Receipt", source_name, {
		"Purchase Receipt": {
			"doctype": "Delivery Note",
			"validation": {
				"docstatus": ["=", 1]
			}
		},
		"Purchase Receipt Item": {
			"doctype": "Delivery Note Item",
			"field_map": {
				"rate": "rate",
				"name": "so_detail",
				"parent": "against_sales_order",
			},
			"postprocess": update_item,
			"condition": lambda doc: abs(doc.delivered_qty) < abs(doc.qty) and doc.delivered_by_supplier!=1
		},
		"Sales Taxes and Charges": {
			"doctype": "Sales Taxes and Charges",
			"add_if_empty": True
		},
		"Sales Team": {
			"doctype": "Sales Team",
			"add_if_empty": True
		}
	}, target_doc, set_missing_values)

	return target_doc

def update_qty(packing_items,qty):
	packing_items['qty'] = packing_items['qty']*qty

def make_stock_entry(doc, method=None):
	stock_items = []
	for item in doc.items:
		packing_items = frappe.get_all("Packing Table",{"parent":item.item_code},['item_code','qty','uom'])
		if packing_items:
			for p in packing_items:
				p['qty'] = p['qty']*item.qty
			stock_items.append(packing_items)
	
	items = [frappe._dict(item) for sublist in stock_items for item in sublist]

	for item in items:
		if not item.get('valuation_rate'):
			valuation_rate = get_valuation_rate(item_code = item['item_code'], company=doc.company)['valuation_rate']
			if valuation_rate == 0:
				item['allow_zero_valuation_rate'] = 1
			else:
				item['valuation_rate'] = valuation_rate
	print(items)
	stock_entry = frappe.get_doc(
									{
										"doctype":"Stock Entry",
										"stock_entry_type":"Material Issue",
										"company":doc.company,
										"posting_date":doc.posting_date,
										"from_warehouse":doc.set_warehouse,
										"set_posting_time":1,
										"items":items
									}
								)
	try:
		# stock_entry.set_missing_item_details()
		stock_entry.set_missing_values()
		stock_entry.insert()
		stock_entry.submit()
		frappe.db.commit()
		frappe.msgprint(_("Stock Entry {0} created for Packaging Items").format(stock_entry.name))
		return stock_entry.name
	except:
		# frappe.db.rollback()
		traceback = frappe.get_traceback()
		frappe.log_error(message=traceback)

def po_restriction_get_permission_query_conditions(user):
	if not user:
		user = frappe.session.user

	if user == "Administrator":
		return ""

	return f"""(`tabPurchase Order`.owner={frappe.db.escape(user)})"""


def po_restriction_has_permission(doc, ptype, user):
	if user == "Administrator":
		return True
	has_po_restriction_role = False
	doc_owners_roles = frappe.get_roles(doc.owner)
	if not "PO Restriction" in frappe.get_roles(user):
		if "PO Restriction" in doc_owners_roles:
			if user == doc.owner:
				return True

	return False