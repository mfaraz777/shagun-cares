import frappe
from frappe.utils import get_url
from frappe.model.mapper import get_mapped_doc
from frappe import _
import erpnext.stock.doctype.purchase_receipt.purchase_receipt as purchase_receipt_module
from erpnext.controllers.stock_controller import make_quality_inspections


class CustomPurchaseReceipt(purchase_receipt_module.PurchaseReceipt):

    def validate(self):
        super().validate()
        default_company = frappe.db.get_single_value(
            "Global Defaults", "default_company"
        )
        for item in self.items:
            item_doc = frappe.get_doc("Item", item.item_code)
            is_inspection_required = (
                item_doc.custom_is_incoming_inspection_required
                or item_doc.custom_is_supplier_test_report_required
                or item_doc.custom_is_third_party_test_report_required
            )
            if default_company:
                default_target_warehouse = frappe.db.get_value(
                    "Item Default",
                    {"parent": item.item_code, "company": default_company},
                    "default_warehouse",
                )
            if not is_inspection_required:
                item.warehouse = (
                    item.custom_target_warehouse_after_qc or default_target_warehouse
                )
            related_po_doc_name = item.purchase_order
            if related_po_doc_name:
                po_doc = frappe.get_doc("Purchase Order", related_po_doc_name)
                for po_item in po_doc.items:
                    if po_item.item_code == item.item_code:
                        item.custom_ordered_quantity = po_item.qty
                        item.custom_ordered_uom = po_item.uom
                        break


@frappe.whitelist()
def custom_make_stock_entry(source_name, target_doc=None):

    purchase_receipt = frappe.get_doc("Purchase Receipt", source_name)
    if purchase_receipt.docstatus != 1:
        frappe.throw(_("Only submitted Purchase Receipts can be used."))

    default_company = frappe.db.get_single_value("Global Defaults", "default_company")

    for item in purchase_receipt.items:

        item_doc = frappe.get_doc("Item", item.item_code)

        is_inspection_required = (
            item_doc.custom_is_incoming_inspection_required
            or item_doc.custom_is_supplier_test_report_required
            or item_doc.custom_is_third_party_test_report_required
        )

        if not is_inspection_required:
            continue

        if default_company:
            default_target_warehouse = frappe.db.get_value(
                "Item Default",
                {"parent": item.item_code, "company": default_company},
                "default_warehouse",
            )

        target_warehouse = (
            item.get("custom_target_warehouse_after_qc") or default_target_warehouse
        )

        if not target_warehouse:
            frappe.throw(
                _(
                    f"Target warehouse not found for item {item.item_code}. "
                    f"Set 'custom_target_warehouse' in Purchase Receipt Item or default warehouse in Item."
                )
            )

        def set_missing_values(source, target):
            target.stock_entry_type = "Material Transfer"
            target.purpose = "Material Transfer"
            target.set_missing_values()

            if target.items:
                target.items[0].t_warehouse = target_warehouse

        stock_entry = get_mapped_doc(
            "Purchase Receipt",
            source_name,
            {
                "Purchase Receipt": {
                    "doctype": "Stock Entry",
                },
                "Purchase Receipt Item": {
                    "doctype": "Stock Entry Detail",
                    "field_map": {
                        "warehouse": "s_warehouse",
                        "parent": "reference_purchase_receipt",
                        "batch_no": "batch_no",
                    },
                    "condition": lambda d: d.name == item.name,
                },
            },
            target_doc,
            set_missing_values,
        )

        if item_doc.has_batch_no:

            batch_no = frappe.get_value(
                "Batch",
                {
                    "reference_doctype": "Purchase Receipt",
                    "reference_name": source_name,
                    "item": item.item_code,
                },
                "name",
            )
            for stock_entry_item in stock_entry.items:
                if stock_entry_item.item_code == item.item_code:
                    stock_entry_item.use_serial_batch_fields = 1
                    stock_entry_item.batch_no = batch_no

        stock_entry.inspection_required = 1
        stock_entry.insert()

        inspection_items = stock_entry.items
        make_quality_inspections(
            stock_entry.doctype, stock_entry.name, inspection_items
        )


def validate(*args, **kwargs):
    # Dummy fallback to prevent Frappe from throwing AttributeError
    pass


def update_goods_in_transit_and_send_mail(doc, method):

    po_doc_name = doc.items[0].purchase_order

    item_code_list = [item.item_code for item in doc.items]

    # update goods in transit
    transit_doc_name_list = frappe.get_all(
        "Goods in Transit",
        {
            "purchase_order": po_doc_name,
            "status": "In Transit",
        },
    )
    transit_doc_found = False
    if transit_doc_name_list:
        for transit_doc_name in transit_doc_name_list:
            transit_doc = frappe.get_doc("Goods in Transit", transit_doc_name)
            for item in transit_doc.goods_in_transit_item:
                if item.item in item_code_list:
                    transit_doc.status = "Delivered"
                    transit_doc.date_of_receipt = frappe.utils.today()
                    transit_doc.save()
                    transit_doc_found = True
                    break
    if not transit_doc_found:
        frappe.msgprint(
            f"No active 'Goods in Transit' record found for PO {po_doc_name}."
        )

    custom_make_stock_entry(doc.name)

    if not doc.items:
        frappe.msgprint("No items found.")
        return
    po_doc_name = None
    for item in doc.items:
        po_doc_name = item.purchase_order
        po_doc = frappe.get_doc("Purchase Order", po_doc_name)
        for po_doc_item in po_doc.items:
            if po_doc_item.item_code == item.item_code:
                po_doc_item.custom_is_purchase_receipt_created = 1
                po_doc_item.custom_dispatch_status = "Received"
        po_doc.save

    email_template = frappe.get_doc("Email Template", "Receipt of Goods")
    subject = email_template.subject

    message_context = {
        "doc": doc,
        "po_doc_link": f"{get_url()}/purchase-orders/{po_doc_name}",
    }

    try:
        message = frappe.render_template(
            email_template.response_html, context=message_context
        )
        supplier_doc_name = doc.supplier
        supplier_doc = frappe.get_doc("Supplier", supplier_doc_name)
        supplier_email = supplier_doc.email_id

        if not supplier_email:
            frappe.msgprint(
                f"Supplier {supplier_doc_name} does not have an email address."
            )
        else:
            frappe.sendmail(
                recipients=[supplier_email],
                subject=subject,
                message=message,
                reference_doctype="Purchase Receipt",
                reference_name=doc.name,
            )
    except Exception:
        frappe.msgprint(f"Sending email to supplier failed. An error occured.")


@frappe.whitelist()
def get_quality_inspection_links(purchase_receipt):
    """
    Get links to quality inspections for a given Purchase Receipt.
    """
    if not purchase_receipt:
        frappe.throw(_("Purchase Receipt name is required."))

    purchase_receipt_doc = frappe.get_doc("Purchase Receipt", purchase_receipt)

    quality_inspections = []

    for item in purchase_receipt_doc.items:
        stock_entry_detail_name = frappe.get_value(
            "Stock Entry Detail",
            {
                "reference_purchase_receipt": purchase_receipt_doc.name,
                "item_code": item.item_code,
            },
            "name",
        )

        if stock_entry_detail_name:
            stock_entry_detail_doc = frappe.get_doc(
                "Stock Entry Detail", stock_entry_detail_name
            )
            stock_entry = stock_entry_detail_doc.parent

            latest_quality_inspection_name = frappe.get_list(
                "Quality Inspection",
                filters={
                    "reference_type": "Stock Entry",
                    "reference_name": stock_entry,
                    "item_code": item.item_code,
                },
                fields=["name"],
                order_by="creation desc",
                limit=1,
            )

            quality_inspection_name = (
                latest_quality_inspection_name[0]["name"]
                if latest_quality_inspection_name
                else None
            )

            # Get the Quality Inspection name using filters
            # quality_inspection_name = frappe.get_value(
            #     "Quality Inspection",
            #     {
            #         "reference_type": "Stock Entry",
            #         "reference_name": stock_entry,
            #         "item_code": item.item_code,
            #     },
            #     "name"
            # )

            if quality_inspection_name:
                quality_inspections.append(
                    {
                        "item_code": item.item_code,
                        "quality_inspection": f"{get_url()}/app/quality-inspection/{quality_inspection_name}",
                    }
                )

    return quality_inspections


@frappe.whitelist()
def get_invoice_quantity(purchase_order, item_name):
    if purchase_order and item_name:
        return frappe.db.get_value(
            "Purchase Order Item",
            filters={"parent": purchase_order, "item_code": item_name},
            fieldname="custom_quantity_dispatched",
        )
    else:
        return


@frappe.whitelist()
def get_invoice_details(purchase_order, item_code):
    po_details_name = frappe.get_all(
        "PO Dispatch Details", filters={"parent": purchase_order}
    )
    for po_detail_name in po_details_name:
        po_detail_doc = frappe.get_doc("PO Dispatch Details", po_detail_name["name"])
        if item_code in po_detail_doc.items:
            result = {
                "invoice_number": po_detail_doc.invoice_number,
                "invoice_date": po_detail_doc.invoice_date,
            }
            return result
