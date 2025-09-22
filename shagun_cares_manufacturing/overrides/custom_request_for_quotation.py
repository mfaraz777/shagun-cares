import frappe
import erpnext.buying.doctype.request_for_quotation.request_for_quotation as rfq_module
def custom_create_rfq_items(sq_doc, supplier, data):
	args = {}
	
	for field in [
		"item_code",
		"item_name",
		"description",
		"qty",
		"rate",
		"conversion_factor",
		"warehouse",
		"material_request",
		"material_request_item",
		"stock_qty",
		"uom",
	]:
		args[field] = data.get(field)

	args.update(
		{
			"request_for_quotation_item": data.name,
			"request_for_quotation": data.parent,
			"supplier_part_no": frappe.db.get_value(
				"Item Supplier", {"parent": data.item_code, "supplier": supplier}, "supplier_part_no"
			),
			"expected_delivery_date": data.get("schedule_date")
		}
	)

	sq_doc.append("items", args)
     
rfq_module.create_rfq_items = custom_create_rfq_items