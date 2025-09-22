# Copyright (c) 2025, Avi Root Info Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class Category(Document):
    def validate(self):
        # Check for existing doc with the same pair (excluding current)
        exists = frappe.db.exists(
            "Category",
            {
                "category_name": self.category_name,
                "item_group": self.item_group,
                "category_code": self.category_code,
                "name": ["!=", self.name],  # exclude self on update
            },
        )
        if exists:
            frappe.throw(f"A Category with category name '{self.category_name}' and item group '{self.item_group}' already exists.")
