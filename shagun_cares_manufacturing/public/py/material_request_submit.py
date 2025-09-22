import frappe
from frappe.model.document import Document


def create_rfq_on_submit(doc, method):

    if doc.material_request_type != "Purchase":
        return

    material_request_doc = frappe.get_doc("Material Request", doc.name)
    if not material_request_doc:
        frappe.throw(f"Material Request {doc.name} not found.")

    for item in material_request_doc.items:
        item_doc = frappe.get_doc("Item", item.item_code)
        item.material_request = material_request_doc.name
        for supplier in item_doc.supplier_items:
            supplier_doc = frappe.get_doc("Supplier", supplier.supplier)
            if not supplier_doc:
                frappe.throw(
                    f"Supplier {supplier.supplier} not found for item {item.item_code}."
                )
            rfq_doc = frappe.new_doc("Request for Quotation")
            rfq_doc.transaction_date = frappe.utils.nowdate()
            rfq_doc.schedule_date = item.schedule_date
            supplier_contact = (
                frappe.get_doc("Contact", supplier_doc.supplier_primary_contact)
                if supplier_doc.supplier_primary_contact
                else None
            )
            if not supplier_contact:
                frappe.throw(
                    f"Primary contact not found for supplier {supplier_doc.name}."
                )
            rfq_doc.append("suppliers", {"supplier": supplier_doc.name, "contact": supplier_contact.name})
            rfq_doc.append(
                "items",
                {
                    "item_code": item.item_code,
                    "schedule_date": item.schedule_date,
                    "qty": item.qty,
                    "uom": item.uom,
                    "warehouse": item.warehouse,
                    "conversion_factor": 1,
                },
            )
            rfq_doc.message_for_supplier = (
                f"Please provide a quote for the item {item.item_code}."
            )
            email_template_doc = frappe.get_doc("Email Template", "Request Supplier Quotation") if frappe.db.exists("Email Template", "Request Supplier Quotation") else None
            if not email_template_doc:
                frappe.throw("Email Template 'Request Supplier Quotation' not found.")
            rfq_doc.email_template = email_template_doc.name
            rfq_doc.save()
            frappe.msgprint(
                f"RFQ {rfq_doc.name} created for supplier {supplier_doc.name} for item {item.item_code}."
            )
