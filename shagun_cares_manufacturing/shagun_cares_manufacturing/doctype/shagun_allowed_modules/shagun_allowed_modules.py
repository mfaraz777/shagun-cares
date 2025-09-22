# Copyright (c) 2025, Avi Root Info Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class ShagunAllowedModules(Document):
    def before_save(self):
        # Get the document state before saving
        old_doc = self.get_doc_before_save()
        
        if old_doc:
            old_children = {row.module: row for row in old_doc.get("modules")}
            new_children = {row.module: row for row in self.get("modules")}
            removed_rows = [name for name in old_children.keys() - new_children.keys()]
            if removed_rows:
                self.handle_removed_child_rows(removed_rows)

    def handle_removed_child_rows(self, removed_rows):
        users = frappe.get_all("User", filters={"name": ["!=", "Administrator"]})

        for user_dict in users:
            user_doc = frappe.get_doc("User", user_dict.name)

            existing_modules = {row.module for row in user_doc.block_modules}

            for module_name in removed_rows:
                if module_name not in existing_modules:
                    row = user_doc.append("block_modules", {})
                    row.module = module_name
            user_doc.save()
