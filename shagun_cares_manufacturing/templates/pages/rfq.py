from erpnext.templates.pages.rfq import *

def get_context(context):
	context_doc = frappe.get_doc(frappe.form_dict.doctype, frappe.form_dict.name)
	allowed_items = {
        row.item_code for row in context_doc.custom_item_supplier if row.supplier == get_supplier()
    }
	filtered_items = []
	for row in context_doc.items:
		if row.item_code in allowed_items:
			filtered_items.append(row)
	context_doc.items = filtered_items
	context.no_cache = 1
	context.show_sidebar = True
	context.doc = context_doc or frappe.get_doc(frappe.form_dict.doctype, frappe.form_dict.name)
	context.parents = frappe.form_dict.parents
	context.doc.supplier = get_supplier()
	context.doc.rfq_links = get_link_quotation(context.doc.supplier, context.doc.name)
	unauthorized_user(context.doc.supplier)
	update_supplier_details(context)
	context["title"] = frappe.form_dict.name