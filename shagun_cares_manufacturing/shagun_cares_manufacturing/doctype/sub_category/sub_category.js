// Copyright (c) 2025, Avi Root Info Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Sub Category', {
  item_group(frm) {
    frm.set_query('category', () => {
      return {
        filters: {
          item_group: frm.doc.item_group,
          is_active:1
        }
      };
    });
    frm.set_value('category', null);
  },

  onload(frm) {
    frm.set_query('category', () => {
      return {
        filters: {
          item_group: frm.doc.item_group,
          is_active:1
        }
      };
    });
  }
});

