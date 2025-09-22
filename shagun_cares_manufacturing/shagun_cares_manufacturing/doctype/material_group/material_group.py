# Copyright (c) 2025, Avi Root Info Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class MaterialGroup(Document):
    def validate(self):
        # Check for existing doc with the same combination (excluding current)
        exists = frappe.db.exists(
            "Material Group",
            {
                "material_group_name": self.material_group_name,
                "group_code": self.group_code,
                "category": self.category,
                "name": ["!=", self.name],  # exclude self on update
            },
        )
        if exists:
            frappe.throw(
                f"A Material Group with name '{self.material_group_name}', code '{self.group_code}', and category '{self.category}' already exists."
            )

