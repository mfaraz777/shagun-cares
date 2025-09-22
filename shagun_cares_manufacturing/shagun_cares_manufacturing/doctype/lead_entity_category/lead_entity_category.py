# Copyright (c) 2025, Avi Root Info Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class LeadEntityCategory(Document):

    def validate(self):

        existing = frappe.db.exists(
            "Lead Entity-Category",
            {
                "lead_entity": self.lead_entity,
                "lead_category": self.lead_category,
                "name": ["!=", self.name],
            },
        )

        if existing:
            frappe.throw(
                f"A record with entity {self.lead_entity} and category {self.lead_category} already exsits!"
            )
