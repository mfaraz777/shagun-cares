import frappe


@frappe.whitelist()
def get_invoice_quantity(purchase_receipt, item_name):
    if purchase_receipt and item_name:
        return frappe.db.get_value(
            "Purchase Receipt Item",
            filters={"parent": purchase_receipt, "item_code": item_name},
            fieldname="custom_invoice_quantity",
        )
    else:
        return


@frappe.whitelist()
def get_receipt_quantity(purchase_receipt, item_name):
    if purchase_receipt and item_name:
        return frappe.db.get_value(
            "Purchase Receipt Item",
            filters={"parent": purchase_receipt, "item_code": item_name},
            fieldname="qty",
        )
    else:
        return


@frappe.whitelist()
def get_invoice_details(purchase_receipt):
    pr_doc = frappe.get_doc("Purchase Receipt", purchase_receipt)
    return {
        "invoice_number": pr_doc.custom_supplier_invoice_number,
        "invoice_date": pr_doc.custom_supplier_invoice_date,
    }
