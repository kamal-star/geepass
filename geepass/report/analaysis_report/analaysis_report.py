import copy
import frappe
from frappe import _
from frappe.query_builder.functions import IfNull, Sum, Count
from frappe.utils import date_diff, flt, getdate


def execute(filters=None):
    if not filters:
        return [], [], None, []

    validate_filters(filters)

    columns = get_columns(filters)
    data = get_data(filters)

    if not data:
        return columns, [], None, []

    data, chart = prepare_data(data, filters)

    return columns, data, None, chart


def validate_filters(filters):
    if date_diff(filters.get("to_date"), filters.get("from_date")) < 0:
        frappe.throw(_("To Date cannot be before From Date"))


def get_data(filters):
    po = frappe.qb.DocType("Purchase Order")
    poi = frappe.qb.DocType("Purchase Order Item")
    pri = frappe.qb.DocType("Purchase Receipt Item")
    pii = frappe.qb.DocType("Purchase Invoice Item")
    dni = frappe.qb.DocType("Delivery Note Item")
    sii = frappe.qb.DocType("Sales Invoice Item")

    query = (
        frappe.qb.from_(po)
        .join(poi).on(poi.parent == po.name)

        .left_join(pri).on(pri.purchase_order_item == poi.name)
        .left_join(pii).on(pii.po_detail == poi.name)

        .left_join(dni).on(dni.purchase_order == po.name)

        # ✅ SALES INVOICE JOIN BASED ON PURCHASE ORDER
        .left_join(sii).on(sii.purchase_order == po.name)

        .select(
            po.transaction_date.as_("date"),
            poi.schedule_date.as_("required_date"),
            po.name.as_("purchase_order"),
            po.status,
            po.supplier,
            poi.project,
            poi.item_code,

            poi.qty,
            poi.received_qty,
            (poi.qty - poi.received_qty).as_("pending_qty"),

            Sum(IfNull(pii.qty, 0)).as_("billed_qty"),

            poi.base_amount.as_("amount"),
            (poi.received_qty * poi.base_rate).as_("received_qty_amount"),

            (poi.billed_amt * IfNull(po.conversion_rate, 1)).as_("billed_amount"),
            (poi.base_amount - (poi.billed_amt * IfNull(po.conversion_rate, 1))).as_("pending_amount"),

            # ✅ ALL COUNTS FIXED
            Count(pri.name).distinct().as_("purchase_receipt_count"),
            Count(pii.name).distinct().as_("purchase_invoice_count"),
            Count(dni.name).distinct().as_("delivery_note_count"),
            Count(sii.name).distinct().as_("sales_invoice_count"),

            po.set_warehouse.as_("warehouse"),
            po.company,
            poi.name,
        )
        .where(
            (po.docstatus == 1) &
            (po.status.notin(("Stopped", "Closed")))
        )
        .groupby(poi.name)
        .orderby(po.transaction_date)
    )

    if filters.get("company"):
        query = query.where(po.company == filters.company)

    if filters.get("name"):
        query = query.where(po.name == filters.name)

    if filters.get("project"):
        query = query.where(poi.project == filters.project)

    if filters.get("status"):
        query = query.where(po.status.isin(filters.status))

    if filters.get("from_date") and filters.get("to_date"):
        query = query.where(
            po.transaction_date.between(filters.from_date, filters.to_date)
        )

    return query.run(as_dict=True)


def prepare_data(rows, filters):
    pending_total = 0
    billed_total = 0

    po_map = {}

    for r in rows:
        r["qty_to_bill"] = flt(r.qty) - flt(r.billed_qty)

        pending_total += flt(r.pending_amount)
        billed_total += flt(r.billed_amount)

        if filters.get("group_by_po"):
            po = r.purchase_order

            if po not in po_map:
                po_map[po] = copy.deepcopy(r)
            else:
                row = po_map[po]

                row.required_date = min(
                    getdate(row.required_date),
                    getdate(r.required_date)
                )

                for f in [
                    "qty", "received_qty", "pending_qty", "billed_qty",
                    "qty_to_bill", "amount", "received_qty_amount",
                    "billed_amount", "pending_amount",
                    "purchase_receipt_count",
                    "purchase_invoice_count",
                    "delivery_note_count",
                    "sales_invoice_count"
                ]:
                    row[f] = flt(row.get(f)) + flt(r.get(f))

    if filters.get("group_by_po"):
        rows = list(po_map.values())

    chart = {
        "data": {
            "labels": ["Pending Amount", "Billed Amount"],
            "datasets": [{"values": [pending_total, billed_total]}],
        },
        "type": "donut",
        "height": 300,
    }

    return rows, chart


def get_columns(filters):
    cols = [
        {"label": _("Date"), "fieldname": "date", "fieldtype": "Date", "width": 90},
        {"label": _("Required By"), "fieldname": "required_date", "fieldtype": "Date", "width": 90},
        {"label": _("Purchase Order"), "fieldname": "purchase_order", "fieldtype": "Link", "options": "Purchase Order", "width": 160},
        {"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 120},
        {"label": _("Supplier"), "fieldname": "supplier", "fieldtype": "Link", "options": "Supplier", "width": 140},
        {"label": _("Project"), "fieldname": "project", "fieldtype": "Link", "options": "Project", "width": 120},
    ]

    if not filters.get("group_by_po"):
        cols.append({
            "label": _("Item Code"),
            "fieldname": "item_code",
            "fieldtype": "Link",
            "options": "Item",
            "width": 120,
        })

    cols.extend([
        {"label": _("Qty"), "fieldname": "qty", "fieldtype": "Float", "width": 100},
        {"label": _("Received Qty"), "fieldname": "received_qty", "fieldtype": "Float", "width": 110},
        {"label": _("Pending Qty"), "fieldname": "pending_qty", "fieldtype": "Float", "width": 110},
        {"label": _("Billed Qty"), "fieldname": "billed_qty", "fieldtype": "Float", "width": 110},
        {"label": _("Qty to Bill"), "fieldname": "qty_to_bill", "fieldtype": "Float", "width": 110},

        {"label": _("Amount"), "fieldname": "amount", "fieldtype": "Currency", "options": "Company:company:default_currency", "width": 120},
        {"label": _("Billed Amount"), "fieldname": "billed_amount", "fieldtype": "Currency", "options": "Company:company:default_currency", "width": 120},
        {"label": _("Pending Amount"), "fieldname": "pending_amount", "fieldtype": "Currency", "options": "Company:company:default_currency", "width": 130},
        {"label": _("Received Qty Amount"), "fieldname": "received_qty_amount", "fieldtype": "Currency", "options": "Company:company:default_currency", "width": 140},

        {"label": _("Purchase Receipts"), "fieldname": "purchase_receipt_count", "fieldtype": "Int", "width": 130},
        {"label": _("Purchase Invoices"), "fieldname": "purchase_invoice_count", "fieldtype": "Int", "width": 130},
        {"label": _("Delivery Notes"), "fieldname": "delivery_note_count", "fieldtype": "Int", "width": 130},
        {"label": _("Sales Invoices"), "fieldname": "sales_invoice_count", "fieldtype": "Int", "width": 130},

        {"label": _("Warehouse"), "fieldname": "warehouse", "fieldtype": "Link", "options": "Warehouse", "width": 120},
        {"label": _("Company"), "fieldname": "company", "fieldtype": "Link", "options": "Company", "width": 120},
    ])

    return cols
 
