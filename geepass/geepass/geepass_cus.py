import frappe
import erpnext
from frappe.model.naming import make_autoname
from frappe.model.mapper import get_mapped_doc
from erpnext.stock.doctype.item.item import get_item_defaults
from frappe.utils import cint, get_datetime, formatdate, flt
from frappe import _


@frappe.whitelist()
def create_item(company, buyer, uom, description, item_group=None, is_stock_item=None, valuation_rate=0, is_customer_provided_item=None, customer=None, is_purchase_item=None, opening_stock=None):
	# if not frappe.db.exists("Item", item_code):
    if (frappe.get_value("Item Group",item_group,"item_group_code")) and (frappe.get_value("Customer",buyer,"buyer_initials")): 
        igc = frappe.get_value("Item Group",item_group,"item_group_code")
        bi = frappe.get_value("Customer",buyer,"buyer_initials")
    else:
        frappe.throw(_("Please make sure customer initals and item group code is present"))
    MM = formatdate(get_datetime(),"MM")
    YY = formatdate(get_datetime(),"YY")
    item_code = make_autoname(bi + igc + MM + YY + ".####")
    if not frappe.db.exists("Item", item_code):
        item = frappe.new_doc("Item")
        item.item_code = item_code
        item.stock_uom = uom
        item.item_name = item_code
        item.description = description or item_code
        item.item_group = item_group or "All Item Groups"
        item.is_stock_item = is_stock_item or 1
        item.opening_stock = opening_stock or 0
        item.valuation_rate = valuation_rate or 0.0
        item.is_purchase_item = 1
        item.buyer = buyer
        item.buyer_initial = bi
        item.is_customer_provided_item = is_customer_provided_item
        item.customer = customer or ''
        item.append("item_defaults", {
            "default_warehouse": frappe.db.get_singles_value("Stock Settings","default_warehouse")                                   ,
            "company": company
        })
        item.save()
    else:
        item = frappe.get_doc("Item", item_code)
    return item


@frappe.whitelist()
def ping():
    frappe.throw(_("Pong"))
    

@frappe.whitelist()
def make_sales_order(source_name,target):

    def update_item(obj, target, source_parent):
        target.stock_qty = flt(obj.qty) * flt(obj.conversion_factor)
        item = get_item_defaults(target.item_code, source_parent.company)
        if item:
            target.item_name = item.get("item_name")
            target.description = item.get("description")
            target.uom = item.get("stock_uom")
            target.po_rate = item.get("rate")
            target.purchase_order = source_name

    doclist = get_mapped_doc("Purchase Order", source_name, {
        "Purchase Order": {
            "doctype": "Sales Order",
            "validation": {
                    "docstatus": ["=", 1]
                }
        },
        "Purchase Order Item": {
            "doctype": "Sales Order Item",
            "field_map": {
                    "parent": "purchase_order_item"
                },
            "postprocess": update_item
        }
    },target)
    doclist.inter_company_order_reference = ""
    doclist.selling_price_list = "Selling"
    buyer = frappe.db.get_value("Purchase Order",source_name,"buyer")
    doclist.customer = buyer
    return doclist

def update_items_in_carton(carton,item,pr):
    if frappe.db.exists("Carton Details",carton):
        carton = frappe.get_doc("Carton Details",carton)
        cbm = flt(flt(flt(item.l) * flt(item.breadth) * flt(item.height))/1000000)
        carton.append("table", {
            "item": item.item_code,
            "qty": item.qty,
            "gr_wt": item.gr_wt,
            "net_wt": item.net_wt,
            "length": item.l,
            "breadth": item.breadth,
            "height": item.height,
            "cbm":cbm,
            "purchase_receipt":pr
        })
        carton.save()
        frappe.db.commit()
        return frappe.msgprint(_("Carton {0} updated").format(carton))

def update_pri(carton,name):
    frappe.db.sql(''' update `tabPurchase Receipt Item` set cartons = %s where name = %s''',(carton,name))
    # frappe.db.commit()
    return frappe.msgprint(_("{0} carton updated").format(carton))


def _create_carton(item):
    c = frappe.new_doc("Carton Details")
    c.cartons_name = item.carton_name
    c.length = item.l
    c.breadth = item.breadth
    c.height = item.height
    c.package = item.package
    c.net_wt = item.net_wt*item.package
    c.gr_wt = item.gr_wt*item.package
    c.purchase_receipt = item.parent
    cbm_1 = flt(flt(item.l * item.breadth * item.height) / 1000000)
    cbm = flt(cbm_1*item.package)
    c.cbm = cbm
    c.append("table", {
        "item": item.item_code,
        "qty": item.qty,
        "gr_wt": item.gr_wt,
        "net_wt": item.net_wt,
        "length": item.l,
        "breadth": item.breadth,
        "height": item.height,
        "cbm": cbm,
        "purchase_receipt": item.parent
    })
    c.insert()
    frappe.db.commit()
    d = frappe.utils.get_link_to_form('Carton Details', c.name)
    frappe.msgprint(_("Carton {0} Created").format(d))
    return c.name


def create_carton(doc,method):
    pr = frappe.get_doc("Purchase Receipt",doc.name)
    for i in pr.items:
        if frappe.db.exists("Carton Details",i.carton_name):
            d = frappe.get_cached_doc("Carton Details",i.carton_name)
            frappe.set_value("Purchase Receipt Item",i.name,"cartons",d.name)
            # frappe.db.commit()
            # i.save()
            i.reload()
            # i.update(cartons)
            update_items_in_carton(i.carton_name,i,pr.name)
            frappe.msgprint(_("Carton {0} already exists").format(d))
        else:
            # pass
            cd = _create_carton(i)
            frappe.set_value("Purchase Receipt Item", i.name, "cartons", cd)
            # update_pri(cd,i.name)
            # i.save()
            i.reload()
    frappe.db.commit()
    # pr.save()
    pr.reload()
    # pr.update(doc)
    
    # import time
    # time.sleep(10)
    # for i in pr.items:
    #     if frappe.db.exists("Carton Details",i.carton_name):
    #        pass
    #     else:
    #         cd = _create_carton(i)
    #         update_items_in_carton(cd,i,pr.name)
    # frappe.db.commit()
    # pr.save()
    # pr.reload()


def unlink_carton_(purchase_receipt_item):
    pri = frappe.get_doc("Purchase Receipt Item", purchase_receipt_item)
    # pri.db_set("cartons","") 
    frappe.db.sql('''update `tabPurchase Receipt Item` set cartons=null where name = %s ''',(pri.name))
    

@frappe.whitelist()
def unlink_carton(doc,method):
    # frappe.msgprint("hello")
    pri = frappe.get_list("Purchase Receipt Item",filters={"parent":doc.name})
    for d in pri:
        frappe.db.sql('''update `tabPurchase Receipt Item` set cartons=null, carton_name=null where name = %s ''',(d.name))
        frappe.db.sql('''update `tabCarton Item` set purchase_receipt=null where purchase_receipt = %s ''',(doc.name))
        frappe.msgprint(_("{0} unlinked".format(d.name)))
        frappe.db.commit()


# @frappe.whitelist()
# def download_raw_materials(doctype,docname):
#     from frappe.utils.csvutils import build_csv_response

# 	doc = frappe.get_doc(doctype, docname)
# 	doc.check_permission()

# 	item_list = [['Item Code', 'MC Code Item Description', 'Stock UOM', 'Required Qty', 'Warehouse',
# 		'projected Qty', 'Actual Qty']]

# 	# doc = doc.as_dict()
# 	# for d in get_items_for_material_requests(doc, ignore_existing_ordered_qty=True):
# 	for d in doc.items:
# 		item_list.append([d.get('item_code'), d.get('description'), d.get('stock_uom'), d.get('quantity')])	
# 	build_csv_response(item_list, doc.name)
