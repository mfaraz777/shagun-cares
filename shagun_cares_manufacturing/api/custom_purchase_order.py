import frappe
from frappe.utils import get_url
import frappe.utils

import json
from frappe.utils.file_manager import save_file


def send_mail_on_submit(doc, method):

    email_template = frappe.get_doc("Email Template", "Purchase Order submission")
    quotation_doc = frappe.get_doc("Purchase Order", doc.name)
    supplier_doc_name = doc.supplier
    supplier_doc = frappe.get_doc("Supplier", supplier_doc_name)
    supplier_email = supplier_doc.email_id

    relative_path = f"/purchase-orders/{doc.name}"
    po_full_url = get_url(relative_path)
    subject = frappe.render_template(
        email_template.subject, context={"doc": quotation_doc}
    )
    message_context = {"doc": quotation_doc}
    message_context["po_full_url"] = po_full_url
    message = frappe.render_template(
        email_template.response_html, context=message_context
    )

    frappe.sendmail(
        recipients=[supplier_email],
        subject=subject,
        message=message,
        reference_doctype="Purchase Order",
        reference_name=doc.name,
    )


@frappe.whitelist()
def purchase_order_dispatch():

    try:

        po_name = frappe.form_dict.purchase_order
        purchase_order_doc = frappe.get_doc("Purchase Order", po_name)

        # Handle supplier invoice upload
        supplier_invoice_url = None
        supplier_invoice_file = frappe.request.files.get("supplier_invoice")
        if supplier_invoice_file:
            filedoc = frappe.get_doc(
                {
                    "doctype": "File",
                    "file_name": supplier_invoice_file.filename,
                    "attached_to_doctype": "Purchase Order",
                    "attached_to_name": po_name,
                    "is_private": 1,
                    "content": supplier_invoice_file.read(),
                }
            ).insert()
            supplier_invoice_url = filedoc.file_url

        # Handle other doc upload
        other_doc_url = None
        other_doc_file = frappe.request.files.get("other_doc")
        if other_doc_file:
            filedoc = frappe.get_doc(
                {
                    "doctype": "File",
                    "file_name": other_doc_file.filename,
                    "attached_to_doctype": "Purchase Order",
                    "attached_to_name": po_name,
                    "is_private": 1,
                    "content": other_doc_file.read(),
                }
            ).insert()
            other_doc_url = filedoc.file_url

        # --- Handle Test Reports per Item ---
        selected_items = json.loads(frappe.form_dict.selected_items)
        item_codes = ""
        goods_in_transit = frappe.new_doc("Goods in Transit")
        goods_in_transit.purchase_order = po_name
        goods_in_transit.dispatch_date = frappe.utils.today()
        goods_in_transit.status = "In Transit"
        goods_in_transit.courier_service = frappe.form_dict.courier
        goods_in_transit.tracking_id = frappe.form_dict.tracking
        goods_in_transit.invoice_number = frappe.form_dict.invoice_number
        goods_in_transit.invoice_date = frappe.form_dict.invoice_date

        goods_in_transit.save()
        for item in purchase_order_doc.items:
            if item.name in selected_items:
                # updating goods in transit
                goods_in_transit_row = goods_in_transit.append(
                    "goods_in_transit_item", {}
                )
                goods_in_transit_row.item = item.item_code
                goods_in_transit_row.uom = item.uom
                qty_key = f"dispatch_qty_{item.name}"
                dispatch_qty = frappe.form_dict.get(qty_key)
                goods_in_transit_row.quantity_dispatched = dispatch_qty if dispatch_qty else item.qty

                item_codes = item_codes + str(item.item_code) + " , "

                file_key = f"test_report_{item.name}"
                test_report_file = frappe.request.files.get(file_key)

                if test_report_file:
                    filedoc = frappe.get_doc(
                        {
                            "doctype": "File",
                            "file_name": test_report_file.filename,
                            "attached_to_doctype": "Purchase Order",
                            "attached_to_name": po_name,
                            "is_private": 1,
                            "content": test_report_file.read(),
                        }
                    ).insert()
                    item.custom_test_report = filedoc.file_url

                item.custom_dispatch_date = frappe.utils.today()
                item.custom_dispatch_status = "Dispatched"
                item.custom_quantity_dispatched = dispatch_qty if dispatch_qty else item.qty
        goods_in_transit.save()
        # Append invoice & dispatch row
        purchase_order_doc.append(
            "custom_supplier__invoice_and_dispatch_details",
            {
                "dispatch_date": frappe.utils.today(),
                "notes": frappe.form_dict.notes,
                "courier_service": frappe.form_dict.courier,
                "tracking_id": frappe.form_dict.tracking,
                "supplier_invoice": supplier_invoice_url,
                "any_other_supporting_document": other_doc_url,
                "items": item_codes,
                "invoice_number": frappe.form_dict.invoice_number,
                "invoice_date": frappe.form_dict.invoice_date,
            },
        )

        purchase_order_doc.save(ignore_permissions=True)

        # send mail to admin
        email_template = frappe.get_doc("Email Template", "Dispatch of Goods")
        subject = email_template.subject

        message_context = {"doc": goods_in_transit}
        doc_link = f"{get_url()}/app/purchase-order/{po_name}"
        message_context["doc_link"] = doc_link
        message_context["supplier_name"] = purchase_order_doc.supplier_name
        message_context["po_doc_name"] = purchase_order_doc.name
        message = frappe.render_template(
            email_template.response_html, context=message_context
        )
        frappe.sendmail(
            recipients=["rootfaraz76@gmail.com"],
            subject=subject,
            message=message,
            reference_doctype="Goods in Transit",
            reference_name=goods_in_transit.name,
        )
        return {"status": "success"}

    except Exception as e:
        print(e)
