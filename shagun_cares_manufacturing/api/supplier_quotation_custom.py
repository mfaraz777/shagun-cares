import frappe
from frappe import _
import json

from erpnext.accounts.party import get_party_account_currency
from erpnext.buying.doctype.request_for_quotation.request_for_quotation import add_items

from frappe.utils import get_url
from frappe import get_roles
import ast


@frappe.whitelist()
def create_supplier_quotation(doc):

    if isinstance(doc, str):
        doc = json.loads(doc)

    try:
        sq_doc = frappe.get_doc(
            {
                "doctype": "Supplier Quotation",
                "supplier": doc.get("supplier"),
                "terms": doc.get("terms"),
                "company": doc.get("company"),
                "custom_expected_delivery_date": doc.get(
                    "custom_expected_delivery_date"
                ),
                "custom_supporting_document": doc.get("custom_supporting_document"),
                "currency": doc.get("currency")
                or get_party_account_currency(
                    "Supplier", doc.get("supplier"), doc.get("company")
                ),
                "buying_price_list": doc.get("buying_price_list")
                or frappe.db.get_single_value("Buying Settings", "buying_price_list"),
            }
        )
        add_items(sq_doc, doc.get("supplier"), doc.get("items"))
        sq_doc.flags.ignore_permissions = True
        sq_doc.run_method("set_missing_values")
        sq_doc.save()
        frappe.msgprint(_("Supplier Quotation {0} Created").format(sq_doc.name))
        return sq_doc.name
    except Exception:
        return None


def check_price_increase(doc, method):
    should_submit = False
    for item in doc.items:
        if item.custom_make_po == 1:
            should_submit = True
    if not should_submit:
        frappe.throw(
            "Cannot accept this quotation as the items specified are to be bought from another supplier. If you still want to accept this quotation, edit the items table of this document and check the items you need to purchase."
        )
    for item in doc.items:
        result = frappe.db.sql(
            """
            SELECT
                pii.base_rate
            FROM
                `tabPurchase Invoice Item` pii
            INNER JOIN
                `tabPurchase Invoice` pi ON pi.name = pii.parent
            WHERE
                pii.item_code = %s AND pi.docstatus = 1
            ORDER BY
                pi.posting_date DESC, pi.creation DESC
            LIMIT 1
        """,
            (item.item_code,),
            as_dict=True,
        )

        if not result:
            # first time buying
            continue

        allowed_percentage_increase = (
            frappe.get_value(
                "Item", item.item_code, "custom_allowed_percentage_increase_in_price"
            )
            or 5
        )
        multiplying_factor = 1 + (allowed_percentage_increase / 100)

        last_price = result[0].base_rate
        if (
            item.base_rate > last_price * multiplying_factor
            and "Shagun Cares Admin" not in get_roles()
        ):
            frappe.throw(
                f"Item {item.item_code}: Quoted price ({item.base_rate}) exceeds "
                f"last purchase price ({last_price}) by more than {{allowed_percentage_increase}}%. "
                f"Only Administrator can submit."
            )


def send_mail_on_submit(doc, method):

    quotation_doc = frappe.get_doc("Supplier Quotation", doc.name)

    supplier_doc_name = doc.supplier
    supplier_doc = frappe.get_doc("Supplier", supplier_doc_name)

    supplier_email = supplier_doc.email_id
    email_template = frappe.get_doc("Email Template", "Supplier Quotation Accepted")
    subject = frappe.render_template(
        template=email_template.subject, context={"doc": quotation_doc}
    )
    message = frappe.render_template(
        template=email_template.response_html, context={"doc": quotation_doc}
    )

    frappe.sendmail(
        recipients=[supplier_email],
        subject=subject,
        message=message,
        reference_doctype=doc.doctype,
        reference_name=doc.name,
    )


def send_mail_on_quotation_save(doc, method):

    email_template = frappe.get_doc("Email Template", "Receipt of Supplier Quotation")
    email_subject = email_template.subject
    email_context = {"doc": doc}
    rfq_link = (
        f"{get_url()}/app/request-for-quotation/{doc.items[0].request_for_quotation}"
    )
    quotation_link = f"{get_url()}/app/supplier-quotation/{doc.name}"

    email_context["rfq_link"] = rfq_link
    email_context["quotation_link"] = quotation_link

    email_message = frappe.render_template(
        template=email_template.response_html, context=email_context
    )

    admin_email = "rootfaraz76@gmail.com"
    frappe.sendmail(
        recipients=[admin_email],
        subject=email_subject,
        message=email_message,
        reference_doctype="Supplier Quotation",
        reference_name=doc.name,
    )


@frappe.whitelist()
def finalize_supplier_quotations(selected_rows, itemSupplierMap):
    # selected_rows = [
    #     {
    #         "item_code": "Nano Round Bar Uhmwpe 66.00 mm",
    #         "supplier_quotation": "PUR-SQTN-2025-00057",
    #         "request_for_quotation": "PUR-RFQ-2025-00012",
    #     },
    #     {
    #         "item_code": "Round Bar Titanium 25.0 mm Eli",
    #         "supplier_quotation": "PUR-SQTN-2025-00056",
    #         "request_for_quotation": "PUR-RFQ-2025-00012",
    #     },
    #     {
    #         "item_code": "Round Bar Fiber 35.00 mm",
    #         "supplier_quotation": "PUR-SQTN-2025-00058",
    #         "request_for_quotation": "PUR-RFQ-2025-00012",
    #     },
    # ]
    # itemSupplierMap = {
    #     "Nano Round Bar Uhmwpe 66.00 mm": "DEF Suppliers",
    #     "Round Bar Titanium 25.0 mm Eli": "ABC Supplier",
    #     "Round Bar Fiber 35.00 mm": "XYZ Supplier",
    # }

    if selected_rows and itemSupplierMap:

        if isinstance(selected_rows, str):
            try:
                selected_rows = json.loads(selected_rows)
            except json.JSONDecodeError:
                selected_rows = ast.literal_eval(selected_rows)

        if isinstance(itemSupplierMap, str):
            try:
                itemSupplierMap = json.loads(itemSupplierMap)
            except json.JSONDecodeError:
                itemSupplierMap = ast.literal_eval(itemSupplierMap)

        request_for_quotation_name = selected_rows[0]["request_for_quotation"]
        request_for_quotation_doc = frappe.get_doc(
            "Request for Quotation", request_for_quotation_name
        )
        if len(selected_rows) != len(request_for_quotation_doc.items):
            frappe.throw("Please select supplier for all the items.")

        for item_code, supplier in itemSupplierMap.items():
            supplier_quotations_items_list = frappe.get_all(
                "Supplier Quotation Item",
                filters={
                    "request_for_quotation": request_for_quotation_name,
                    "item_code": item_code,
                },
                pluck="name",
            )

            for supplier_quotation_item_name in supplier_quotations_items_list:
                # Get the child row's parent
                parent_name = frappe.get_value(
                    "Supplier Quotation Item", supplier_quotation_item_name, "parent"
                )
                supplier_quotation_doc = frappe.get_doc(
                    "Supplier Quotation", parent_name
                )

                if supplier_quotation_doc.docstatus == 1:
                    frappe.throw("The supplier quotations are already finalized and submitted for one or more items.")

                for child in supplier_quotation_doc.items:
                    if child.name == supplier_quotation_item_name:
                        child.custom_make_po = 1 if supplier_quotation_doc.supplier == supplier else 0

                supplier_quotation_doc.save()
