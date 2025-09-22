# Copyright (c) 2025, Avi Root Info Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
import json
import re
import os


import frappe
import re
import os
import shutil
from frappe.utils import get_site_path
from frappe.model.document import Document


class ThirdPartyQC(Document):

    def validate(self):
        self.rename_files_in_items()
        for row in self.items:

            if row.quantity_to_be_issued > row.quantity_received:
                frappe.throw(
                    f"Quantity to be issued for testing {row.quantity_to_be_issued} cannot be greater than quantity received {row.quantity_received} for item {row.item}"
                )

    def rename_files_in_items(self):
        for row in self.items:
            if row.certificate and row.batch_no:
                self.rename_file(row, row.certificate, row.batch_no)

    def rename_file(self, row, file_url, new_title):
        sanitized_name = self.sanitize_filename(new_title)

        file_record = frappe.get_all(
            "File", filters={"file_url": file_url}, fields=["name", "file_url"]
        )
        if not file_record:
            return

        file_doc = frappe.get_doc("File", file_record[0].name)

        # Preserve extension
        ext = os.path.splitext(file_doc.file_name)[1]
        new_file_name = sanitized_name + ext

        if file_doc.file_name == new_file_name:
            return  # No change needed

        # Determine current path
        old_path = get_site_path(file_doc.file_url.lstrip("/"))  # removes leading slash

        # Determine new path
        folder = "private/files" if file_doc.is_private else "public/files"
        new_path = get_site_path(folder, new_file_name)
        new_url = f"/{folder}/{new_file_name}"

        # Rename the file on disk
        if os.path.exists(old_path):
            shutil.move(old_path, new_path)
        else:
            frappe.throw(f"File not found: {old_path}")

        # Update File document
        file_doc.file_name = new_file_name
        file_doc.file_url = new_url
        file_doc.save(ignore_permissions=True)

        # Update the child row's attach field to reflect the new path
        row.certificate = new_url

    def sanitize_filename(self, name):
        # Replace / with - and remove other invalid characters
        name = name.replace("/", "-")
        return re.sub(r'[\\:"*?<>|]+', "", name).strip()


@frappe.whitelist()
def get_items_from_pr(pr_doc_name):
    pr_doc = frappe.get_doc("Purchase Receipt", pr_doc_name)
    pr_items = pr_doc.items
    third_party_qc_items = []
    for item in pr_items:
        item_name = item.item_code
        item_doc = frappe.get_doc("Item", item_name)
        if item_doc.custom_is_third_party_test_report_required:
            pr_item_name = frappe.get_value(
                "Purchase Receipt Item", {"item_code": item_name, "parent": pr_doc_name}
            )
            pr_item_doc = frappe.get_doc("Purchase Receipt Item", pr_item_name)
            batch_doc_name = frappe.get_value(
                "Batch", {"reference_name": pr_doc_name, "item": item_name}, "name"
            )
            batch_doc = frappe.get_doc("Batch", batch_doc_name)
            row = {}
            row["item"] = item_name
            row["batch_no"] = batch_doc.batch_id
            row["quantity_received"] = int(pr_item_doc.qty)
            row["quantity_to_be_issued"] = 1
            row["unit_of_measure"] = pr_item_doc.uom
            row["remarks"] = ""
            third_party_qc_items.append(row)
    return third_party_qc_items


@frappe.whitelist()
def get_quality_inspection_links(doc):
    if isinstance(doc, str):
        doc = frappe._dict(json.loads(doc))
    # review later
    result = []
    for item in doc.get("items"):
        stock_entry_detail = frappe.get_value(
            "Stock Entry Detail",
            {
                "item_code": item["item"],
                "reference_purchase_receipt": doc["purchase_receipt"],
            },
            "name",
        )

        stock_entry_doc_name = frappe.db.get_value(
            "Stock Entry Detail", stock_entry_detail, ["parent"], as_dict=True
        )

        quality_inspection = frappe.get_value(
            "Quality Inspection",
            {
                "reference_name": stock_entry_doc_name["parent"],
                "item_code": item["item"],
            },
        )

        if quality_inspection:
            qi_doc = frappe.get_doc("Quality Inspection", quality_inspection)
            result.append({"item": item["item"], "qi": quality_inspection})
        else:
            result.append(
                {"item": item["item"], "qi": "Quality Inspection not created yet"}
            )

    return result


@frappe.whitelist()
def get_stock_entry_from_pr(purchase_receipt):
    purchase_receipt_doc = frappe.get_doc("Purchase Receipt", purchase_receipt)
    item_code = purchase_receipt_doc.items[0].item_code
    stock_entry_child_doc = frappe.get_value(
        "Stock Entry Detail",
        {"item_code": item_code, "reference_purchase_receipt": purchase_receipt},
        "name",
    )
    stock_entry_doc_name = frappe.db.get_value(
        "Stock Entry Detail", stock_entry_child_doc, "parent"
    )
    if stock_entry_doc_name:
        stock_entry_doc = frappe.get_doc("Stock Entry", stock_entry_doc_name)
        return {"doctype": "Stock Entry", "name": stock_entry_doc_name}
    else:
        return None


@frappe.whitelist()
def send_mail_to_laboratory(docname=None):

    doc = frappe.get_doc("Third Party QC", docname)

    laboratory = doc.testing_laboratory
    laboratory_doc = frappe.get_doc("Supplier", laboratory)
    lab_email = laboratory_doc.email_id
    email_template = frappe.get_doc(
        "Email Template", "Send materials for third party testing"
    )
    subject = email_template.subject
    message = frappe.render_template(
        template=email_template.response_html, context={"doc": doc}
    )

    frappe.sendmail(
        recipients=[lab_email],
        subject=subject,
        message=message,
        reference_doctype=doc.doctype,
        reference_name=doc.name,
    )


@frappe.whitelist()
def create_and_submit_stock_entry(docname, items, source_warehouse, target_warehouse):

    third_party_doc = frappe.get_doc("Third Party QC", docname)

    items = json.loads(items) if isinstance(items, str) else items

    if not items:
        frappe.throw("No items to transfer.")
    if not source_warehouse or not target_warehouse:
        frappe.throw("Source and Target warehouse are required.")

    se = frappe.new_doc("Stock Entry")
    se.stock_entry_type = "Material Transfer"
    se.from_warehouse = source_warehouse
    se.to_warehouse = target_warehouse

    for row in items:
        if not row["qty"] or row["qty"] < 0:
            frappe.throw(
                f"Quantity to be sent to QC cannot be zero or negative for the item {row['item_code']}"
            )
        se.append(
            "items",
            {
                "use_serial_batch_fields": 1,
                "item_code": row["item_code"],
                "qty": row["qty"],
                "uom": row["uom"],
                "s_warehouse": source_warehouse,
                "t_warehouse": target_warehouse,
                "batch_no": row.get("batch_no"),
            },
        )

    se.insert()
    se.submit()

    return {"name": se.name}


@frappe.whitelist()
def move_stock_to_retain_warehouse(
    docname, items, source_warehouse, target_warehouse, qc_warehouse, purchase_receipt
):
    third_party_doc = frappe.get_doc("Third Party QC", docname)

    items = json.loads(items) if isinstance(items, str) else items

    if not items:
        frappe.throw("No items to transfer.")
    if not source_warehouse or not target_warehouse:
        frappe.throw("Target warehouse and Retain warehouse are required.")

    for item in third_party_doc.items:
        if item.qty_to_retain > item.quantity_to_be_issued:
            frappe.throw(
                f"Quantity to retain {item.qty_to_retain} cannot be greater than quantity {item.quantity_to_be_issued}, that was issued for testing, for item {item.item}"
            )

    for row in items:
        if row["qty_to_retain"] < 0:
            frappe.throw(
                f"Quantity to retain cannot be less than 0 for item {row['item_code']}"
            )

    for row in items:
        try:
            stock_entry_detail_docname = frappe.get_value(
                "Stock Entry Detail",
                {
                    "item_code": row["item_code"],
                    "reference_purchase_receipt": purchase_receipt,
                },
                "name",
            )
            if stock_entry_detail_docname:
                stock_entry_detail_doc = frappe.get_doc(
                    "Stock Entry Detail", stock_entry_detail_docname
                )
                stock_entry_doc_name = stock_entry_detail_doc.parent
                if stock_entry_doc_name:
                    stock_entry_doc = frappe.get_doc(
                        "Stock Entry", stock_entry_doc_name
                    )
                    for stock_entry_item in stock_entry_doc.items:
                        if row["item_code"] == stock_entry_item.item_code:
                            stock_entry_item.qty = (
                                stock_entry_item.qty - row["qty_to_retain"]
                            )
                            break

                    stock_entry_doc.save()
        except Exception as e:
            print(e)

    # move quantity from third party to retain

    is_third_party_to_retain = False
    for row in items:
        if row["qty_to_retain"] > 0:
            is_third_party_to_retain = True
            break

    if not items:
        frappe.throw(
            "No items to transfer from third party warehouse to retain warehouse."
        )

    if is_third_party_to_retain:
        se = frappe.new_doc("Stock Entry")
        se.stock_entry_type = "Material Transfer"
        se.from_warehouse = source_warehouse
        se.to_warehouse = target_warehouse

        for row in items:
            if row["qty_to_retain"] > 0:
                se.append(
                    "items",
                    {
                        "use_serial_batch_fields": 1,
                        "item_code": row["item_code"],
                        "qty": row["qty_to_retain"],
                        "uom": row["uom"],
                        "s_warehouse": source_warehouse,
                        "t_warehouse": target_warehouse,
                        "batch_no": row.get("batch_no"),
                    },
                )

        se.insert()
        se.submit()

    # move quantity from third party to QC
    is_third_party_to_qc = False
    for row in items:
        if row["qty"] - row["qty_to_retain"] > 0:
            is_third_party_to_qc = True
            break
    if is_third_party_to_qc:
        re = frappe.new_doc("Stock Entry")
        re.stock_entry_type = "Material Transfer"
        re.from_warehouse = source_warehouse
        re.to_warehouse = qc_warehouse

        for row in items:
            if row["qty"] - row["qty_to_retain"] > 0:
                re.append(
                    "items",
                    {
                        "use_serial_batch_fields": 1,
                        "item_code": row["item_code"],
                        "qty": row["qty"] - row["qty_to_retain"],
                        "uom": row["uom"],
                        "s_warehouse": source_warehouse,
                        "t_warehouse": qc_warehouse,
                        "batch_no": row.get("batch_no"),
                    },
                )

        re.insert()
        re.submit()


@frappe.whitelist()
def send_mail_to_laboratory_after_receiveing(docname=None):

    doc = frappe.get_doc("Third Party QC", docname)

    laboratory = doc.testing_laboratory
    laboratory_doc = frappe.get_doc("Supplier", laboratory)
    lab_email = laboratory_doc.email_id
    email_template = frappe.get_doc(
        "Email Template", "Receive materials from third party testing"
    )
    subject = email_template.subject
    message = frappe.render_template(
        template=email_template.response_html, context={"doc": doc}
    )

    frappe.sendmail(
        recipients=[lab_email],
        subject=subject,
        message=message,
        reference_doctype=doc.doctype,
        reference_name=doc.name,
    )
