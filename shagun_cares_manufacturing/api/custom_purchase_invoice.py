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

def create_debit_note_from_purchase_invoice(doc, method):
    pass