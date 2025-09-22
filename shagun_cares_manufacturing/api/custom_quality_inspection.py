import frappe
from frappe.utils import cint, flt
import erpnext.stock.doctype.quality_inspection.quality_inspection as quality_inspection_module

def complete_stock_transfer(self):
    if self.inspection_type == "Incoming" and self.reference_type == "Stock Entry" and self.status == "Accepted":
        if frappe.db.exists("Stock Entry", self.reference_name):
            stock_entry_doc = frappe.get_doc("Stock Entry", self.reference_name)
            stock_entry_doc.submit()

def validate_inspection_status(doc, method=None):

    if doc.custom_supplier_quality_inspection_reading:
        for reading in doc.custom_supplier_quality_inspection_reading:
            if not reading.manual_inspection:
                if reading.formula_based_criteria:
                    quality_inspection_module.QualityInspection.set_status_based_on_acceptance_formula(
                        doc, reading
                    )
                else:
                    quality_inspection_module.QualityInspection.set_status_based_on_acceptance_values(
                        doc, reading
                    )
    if not doc.custom_supplier_qc_manual_inspection:
        doc.custom_supplier_quality_inspection_status = "Accepted"
        for reading in doc.custom_supplier_quality_inspection_reading:
            if reading.status == "Rejected":
                doc.custom_supplier_quality_inspection_status = "Rejected"
                frappe.msgprint(
                    (
                        "Supplier QC status set to rejected as there are one or more rejected readings."
                    ),
                    alert=True,
                )
                break

    if not doc.custom_is_supplier_test_report_required:
        doc.custom_supplier_quality_inspection_status = "Accepted"

    if doc.custom_supplier_quality_inspection_status == "Accepted":

        for reading in doc.readings:
            if not reading.manual_inspection:
                if reading.formula_based_criteria:
                    quality_inspection_module.QualityInspection.set_status_based_on_acceptance_formula(
                        doc, reading
                    )
                else:
                    quality_inspection_module.QualityInspection.set_status_based_on_acceptance_values(
                        doc, reading
                    )
        if not doc.manual_inspection:
            doc.custom_incoming_quality_inspection_status = "Accepted"
            for reading in doc.readings:
                if reading.status == "Rejected":
                    doc.custom_incoming_quality_inspection_status = "Rejected"
                    frappe.msgprint(
                        (
                            "Incoming QC Inspection status set to rejected as there are one or more rejected readings."
                        ),
                        alert=True,
                    )
                    break

        if not doc.custom_is_incoming_inspection_required:
            doc.custom_incoming_quality_inspection_status = "Accepted"

        if doc.custom_incoming_quality_inspection_status == "Accepted":

            if doc.custom_third_party_quality_inspection_reading:
                for reading in doc.custom_third_party_quality_inspection_reading:
                    if not reading.manual_inspection:
                        if reading.formula_based_criteria:
                            quality_inspection_module.QualityInspection.set_status_based_on_acceptance_formula(
                                doc, reading
                            )
                        else:
                            quality_inspection_module.QualityInspection.set_status_based_on_acceptance_values(
                                doc, reading
                            )
            if not doc.custom_third_party_qc_manual_inspection:
                doc.custom_third_party_quality_inspection_status = "Accepted"
                if not doc.custom_third_party_qc_manual_inspection:
                    for reading in doc.custom_third_party_quality_inspection_reading:
                        if reading.status == "Rejected":
                            doc.custom_third_party_quality_inspection_status = (
                                "Rejected"
                            )
                            frappe.msgprint(
                                (
                                    "Third Party status set to rejected as there are one or more rejected readings."
                                ),
                                alert=True,
                            )
                            break

            if not doc.custom_is_third_party_test_report_required:
                doc.custom_third_party_quality_inspection_status = "Accepted"

    is_rejected = (
        (doc.custom_supplier_quality_inspection_status == "Rejected")
        or (doc.custom_incoming_quality_inspection_status == "Rejected")
        or (doc.custom_third_party_quality_inspection_status == "Rejected")
    )

    is_pending = (
        (doc.custom_supplier_quality_inspection_status == "Pending")
        or (doc.custom_incoming_quality_inspection_status == "Pending")
        or (doc.custom_third_party_quality_inspection_status == "Pending")
    )

    if is_rejected:
        doc.custom_current_status = "Rejected"
    elif is_pending:
        doc.custom_current_status = "Pending"
    else:
        doc.custom_current_status = "Accepted"


class CustomQualityInspection(quality_inspection_module.QualityInspection):

    def min_max_criteria_passed(self, reading):
        """Determine whether all readings fall in the acceptable range."""
        all_empty = True
        for i in range(1, 11):
            reading_value = reading.get("reading_" + str(i))
            if reading_value:
                all_empty = False
                break
        if all_empty:
            return False
        for i in range(1, 11):
            reading_value = reading.get("reading_" + str(i))
            if reading_value is not None and reading_value.strip():
                result = (
                    flt(reading.get("min_value"))
                    <= quality_inspection_module.parse_float(reading_value)
                    <= flt(reading.get("max_value"))
                )
                if not result:
                    return False
        return True

    @frappe.whitelist()
    def get_item_specification_details(self):
        if not self.quality_inspection_template:
            self.quality_inspection_template = frappe.db.get_value(
                "Item", self.item_code, "quality_inspection_template"
            )

        if not self.quality_inspection_template:
            return

        self.set("readings", [])
        parameters = quality_inspection_module.get_template_details(
            self.quality_inspection_template
        )
        for d in parameters:
            child = self.append("readings", {})
            child.update(d)
            child.status = "Rejected"
            child.parameter_group = frappe.get_value(
                "Quality Inspection Parameter", d.specification, "parameter_group"
            )

    def before_submit(self):
        super().before_submit()


        is_pending = (self.custom_incoming_quality_inspection_status == "Pending") or (self.custom_supplier_quality_inspection_status == "Pending") or (self.custom_third_party_quality_inspection_status == "Pending")

        if is_pending:
            frappe.throw("Inspection is Pending. Please complete remaining Inspections")

        if self.custom_current_status == "Pending":
            frappe.throw("Inspection is Pending. Please complete remaining Inspections")

        if self.custom_current_status == "Rejected":
            self.status = "Rejected"

        if self.custom_current_status == "Accepted":
            self.status = "Accepted"

    def on_submit(self):
        super().on_submit()
        complete_stock_transfer(self)
