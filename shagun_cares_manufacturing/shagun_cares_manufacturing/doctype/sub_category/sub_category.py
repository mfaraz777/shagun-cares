# Copyright (c) 2025, Avi Root Info Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class SubCategory(Document):
    def validate(self):
        # Check for existing doc with the same combination (excluding current)
        exists = frappe.db.exists(
            "Sub Category",
            {
                "category": self.category,
                "subcategory_name": self.subcategory_name,
                "code": self.code,
                "name": ["!=", self.name],  # exclude self on update
            },
        )
        if exists:
            frappe.throw(
                f"A Sub Category with category '{self.category}', subcategory name '{self.subcategory_name}', and code '{self.code}' already exists."
            )

