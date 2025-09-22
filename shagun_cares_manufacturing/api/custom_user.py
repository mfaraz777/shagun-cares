import frappe


def remove_modules(doc, method):
    all_modules = frappe.get_all("Module Def", pluck="name")
    allowed_modules_doc = frappe.get_doc(
        "Shagun Allowed Modules", "Shagun Allowed Modules"
    )
    allowed_modules = [module.module for module in allowed_modules_doc.modules]
    blocked_modules = [
        module for module in all_modules if module not in allowed_modules
    ]
    for module_name in blocked_modules:
        row = doc.append("block_modules", {})
        row.module = module_name
