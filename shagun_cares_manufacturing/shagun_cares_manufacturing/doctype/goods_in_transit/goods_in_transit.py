# Copyright (c) 2025, Avi Root Info Solutions and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


class GoodsinTransit(Document):
    def validate(self):
        for item in self.goods_in_transit_item:
            item.quantity_ordered = frappe.db.get_value(
                "Purchase Order Item",
                {"parent": self.purchase_order, "item_code": item.item},
                "qty",
            )
