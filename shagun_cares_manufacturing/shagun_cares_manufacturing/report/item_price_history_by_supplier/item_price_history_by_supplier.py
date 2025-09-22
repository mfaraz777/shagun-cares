# Copyright (c) 2025, Avi Root Info Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe import _
import json

@frappe.whitelist()
def execute(filters=None):
    """Return columns and data for the report.

    This is the main entry point for the report. It accepts the filters as a
    dictionary and should return columns and data. It is called by the framework
    every time the report is refreshed or a filter is updated.
    """
    
    columns = get_columns()
    data = get_data(filters)
    return columns, data
    

def get_columns() -> list[dict]:
	"""Return columns for the report.

    One field definition per column, just like a DocType field definition.
    """
	return [
        {
            "label": "Invoice Date",
            "fieldname": "invoice_date",
            "fieldtype": "Date",
            "width": 125
        },
        {
            "label": "Purchase Invoice",
            "fieldname": "invoice",
            "fieldtype": "Link",
            "options": "Purchase Invoice",
            "width": 175
        },
        {
            "label": "Item Code",
            "fieldname": "item_code",
            "fieldtype": "Link",
            "options": "Item",
            "width": 225
        },
        {
            "label": "Supplier",
            "fieldname": "supplier",
            "fieldtype": "Link",
            "options": "Supplier",
            "width": 175
        },
        {
            "label": "Rate",
            "fieldname": "rate",
            "fieldtype": "Currency",
            "width": 100
        },
        {
            "label": "Qty",
            "fieldname": "qty",
            "fieldtype": "Float",
            "width": 100
        },
        {
            "label": "Amount",
            "fieldname": "amount",
            "fieldtype": "Currency",
            "width": 120
        },
        {
            "label": "Supplier Invoice",
            "fieldname": "supplier_invoice",
            "fieldtype": "Data",
            "width": 135
        },
        {
            "label": "Supplier Invoice Number",
            "fieldname": "supplier_invoice_number",
            "fieldtype": "Int",
            "width": 200
        },
        {
            "label": "Supplier Invoice Date",
            "fieldname": "supplier_invoice_date",
            "fieldtype": "Date",
            "width": 200
        }
    ]

def get_data(filters) -> list[dict]:
    conditions = ["pi.docstatus = 1"]
    query_filters = {}

    if isinstance(filters, str):
        filters = json.loads(filters)

    if filters.get("item_code"):
        conditions.append("pii.item_code = %(item_code)s")
        query_filters["item_code"] = filters["item_code"]

    if filters.get("supplier"):
        conditions.append("pi.supplier = %(supplier)s")
        query_filters["supplier"] = filters["supplier"]

    limit = filters.get("limit")

    sql = f"""
        SELECT
            pi.posting_date AS invoice_date,
            pi.name AS invoice,
            pii.item_code,
            pi.supplier,
            pii.rate,
            pii.qty,
            pii.amount,
            po.custom_supplier_invoice as supplier_invoice,
            pr.custom_supplier_invoice_number as supplier_invoice_number,
            pr.custom_supplier_invoice_date as supplier_invoice_date
        FROM
            `tabPurchase Invoice Item` pii
        JOIN
            `tabPurchase Invoice` pi ON pii.parent = pi.name
        LEFT JOIN
            `tabPurchase Order` po ON pii.purchase_order = po.name
        LEFT JOIN
            `tabPurchase Receipt` pr on pii.purchase_receipt = pr.name
        WHERE
            {" AND ".join(conditions)}
        ORDER BY
            pi.posting_date DESC,
            pi.name DESC
        LIMIT {limit}
    """

    raw_data = frappe.db.sql(sql, query_filters, as_dict=True)

    # Convert the file path to a clickable hyperlink
    for row in raw_data:
        file_url = row.get("supplier_invoice")
        if file_url:
            row["supplier_invoice"] = f"<a href='{file_url}' target='_blank'>View File</a>"
    return raw_data
