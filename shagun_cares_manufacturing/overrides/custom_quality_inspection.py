import frappe
import json
from frappe.model.document import Document
from shagun_cares_manufacturing.overrides.quality_inspection_override import (
    custom_get_template_details,
)


@frappe.whitelist()
def get_custom_supplier_quality_inspection_template(doc):
    doc = frappe._dict(json.loads(doc))

    if not doc.get("custom_supplier_quality_inspection_template"):
        if doc.custom_is_supplier_test_report_required:
            return frappe.db.get_value(
                "Item", doc.item_code, "custom_supplier_test_report"
            )
        else:
            return ""


@frappe.whitelist()
def get_custom_third_party_quality_inspection_template(doc):
    doc = frappe._dict(json.loads(doc))

    if not doc.get("custom_third_party_quality_inspection_template"):
        if doc.custom_is_third_party_test_report_required:
            return frappe.db.get_value(
                "Item", doc.item_code, "custom_third_party_test_report"
            )
        else:
            return ""


@frappe.whitelist()
def get_supplier_quality_inspection_template_details(doc):
    doc = frappe._dict(json.loads(doc))

    if not doc.get("custom_supplier_quality_inspection_template"):
        doc.custom_supplier_quality_inspection_template = frappe.db.get_value(
            "Item", doc.item_code, "custom_supplier_test_report"
        )

    if not doc.custom_supplier_quality_inspection_template:
        return {"readings": []}

    parameters = custom_get_template_details(
        doc.custom_supplier_quality_inspection_template
    )

    readings = []
    for d in parameters:
        if not isinstance(d, dict):
            continue
        row = d.copy()
        row["status"] = "Rejected"
        row["parameter_group"] = frappe.get_value(
            "Quality Inspection Parameter", d.get("specification"), "parameter_group"
        )
        readings.append(row)

    return {"readings": readings}


@frappe.whitelist()
def get_third_party_inspection_template_details(doc):
    doc = frappe._dict(json.loads(doc))

    if not doc.get("custom_third_party_quality_inspection_template"):
        doc.custom_third_party_quality_inspection_template = frappe.db.get_value(
            "Item", doc.item_code, "custom_third_party_test_report"
        )

    if not doc.custom_third_party_quality_inspection_template:
        return {"readings": []}

    parameters = custom_get_template_details(
        doc.custom_third_party_quality_inspection_template
    )

    readings = []
    for d in parameters:
        if not isinstance(d, dict):
            continue
        row = d.copy()
        row["status"] = "Rejected"
        row["parameter_group"] = frappe.get_value(
            "Quality Inspection Parameter", d.get("specification"), "parameter_group"
        )
        readings.append(row)

    return {"readings": readings}


@frappe.whitelist()
def get_third_party_qc_doc(inspection_type, reference_type, reference_name, item_code):
    if (
        inspection_type == "Incoming"
        and reference_type == "Stock Entry"
        and reference_name
    ):
        stock_entry_detail_doc_name = frappe.get_value(
            "Stock Entry Detail",
            {"parent": reference_name, "item_code": item_code},
            "name",
        )
        if stock_entry_detail_doc_name:
            stock_entry_detail_doc = frappe.get_doc(
                "Stock Entry Detail", stock_entry_detail_doc_name
            )
            purchase_receipt_doc_name = (
                stock_entry_detail_doc.reference_purchase_receipt
            )
            if purchase_receipt_doc_name:
                result = frappe.db.sql(
                    """
                SELECT parent.*
                FROM `tabThird Party QC` parent
                JOIN `tabThird Party QC Item` child
                    ON parent.name = child.parent
                WHERE parent.purchase_receipt = %s
                AND child.item = %s
                ORDER BY parent.creation DESC
                LIMIT 1
                """,
                    (purchase_receipt_doc_name, item_code),
                    as_dict=True,
                )
                if len(result) > 0:
                    return result[0]
                else:
                    return None

