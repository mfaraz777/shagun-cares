import frappe

def move_rejected_stocks(doc, method):
    pr_doc_name = doc.items[0].reference_purchase_receipt
    pr_doc = frappe.get_doc("Purchase Receipt", pr_doc_name)

    items_in_pr_doc = [item.item_code for item in pr_doc.items]
    items_in_se_doc = [item.item_code for item in doc.items]

    items_rejected = list(set(items_in_pr_doc)-set(items_in_se_doc))

    for item in items_rejected:
        pass