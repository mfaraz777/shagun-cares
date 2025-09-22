import frappe
import erpnext.stock.doctype.quality_inspection_template.quality_inspection_template as quality_inspection_template_module


def custom_get_template_details(template):

    if not template:
        return []

    return frappe.get_all(
        "Item Quality Inspection Parameter",
        fields=[
            "specification",
            "value",
            "acceptance_formula",
            "numeric",
            "formula_based_criteria",
            "min_value",
            "max_value",
            "custom_unit",
        ],
        filters={"parenttype": "Quality Inspection Template", "parent": template},
        order_by="idx",
    )


quality_inspection_template_module.get_template_details = custom_get_template_details
