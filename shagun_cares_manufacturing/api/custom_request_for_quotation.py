import frappe
from erpnext.accounts.party import get_party_details
from erpnext.buying.doctype.request_for_quotation.request_for_quotation import (
    RequestforQuotation,
)
from frappe.utils.user import get_user_fullname
from frappe import _

STANDARD_USERS = ("Guest", "Administrator")


@frappe.whitelist()
def get_supplier(item_code):
    supplier_info = []
    item_doc = frappe.get_doc("Item", item_code)
    suppliers = item_doc.supplier_items
    if suppliers:
        for supplier in suppliers:
            details = get_party_details(party=supplier.supplier, party_type="Supplier")
            supplier_info.append(
                {
                    "supplier": supplier.supplier,
                    "contact": details.contact_person,
                    "email_id": details.contact_email,
                    "item_code": item_code,
                }
            )
    return supplier_info


class CustomRequestforQuotation(RequestforQuotation):

    def supplier_rfq_mail(self, data, update_password_link, rfq_link, preview=False):
        full_name = get_user_fullname(frappe.session["user"])
        if full_name == "Guest":
            full_name = "Administrator"

        doc_args = self.as_dict()

        supplier_items = []

        if self.custom_item_supplier:
            supplier_item_codes = [
                row.item_code
                for row in self.custom_item_supplier
                if row.supplier == data.get("supplier")
            ]
            supplier_items = [
                item for item in self.items if item.item_code in supplier_item_codes
            ]

        if not supplier_items:
            return

        doc_args["items"] = supplier_items

        if data.get("contact"):
            contact = frappe.get_doc("Contact", data.get("contact"))
            doc_args["contact"] = contact.as_dict()

        doc_args.update(
            {
                "supplier": data.get("supplier"),
                "supplier_name": data.get("supplier_name"),
                "update_password_link": f'<a href="{update_password_link}" class="btn btn-default btn-xs" target="_blank">{_("Set Password")}</a>',
                "portal_link": f'<a href="{rfq_link}" class="btn btn-default btn-xs" target="_blank"> {_("Submit your Quotation")} </a>',
                "user_fullname": full_name,
            }
        )

        if not self.email_template:
            return

        email_template = frappe.get_doc("Email Template", self.email_template)
        message = frappe.render_template(email_template.response_, doc_args)
        subject = frappe.render_template(email_template.subject, doc_args)
        sender = (
            frappe.session.user not in STANDARD_USERS and frappe.session.user or None
        )

        if preview:
            return {"message": message, "subject": subject}

        attachments = []
        if self.send_attached_files:
            attachments = self.get_attachments()

        if self.send_document_print:
            supplier_language = frappe.db.get_value(
                "Supplier", data.supplier, "language"
            )
            system_language = frappe.db.get_single_value("System Settings", "language")
            attachments.append(
                frappe.attach_print(
                    self.doctype,
                    self.name,
                    doc=self,
                    print_format=self.meta.default_print_format or "Standard",
                    lang=supplier_language or system_language,
                    letterhead=self.letter_head,
                )
            )

        self.send_email(data, sender, subject, message, attachments)
