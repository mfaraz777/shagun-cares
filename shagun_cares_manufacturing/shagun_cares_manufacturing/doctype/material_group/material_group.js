// Copyright (c) 2025, Avi Root Info Solutions and contributors
// For license information, please see license.txt

frappe.ui.form.on('Material Group', {
  setup: function (frm) {
    frm.set_query('category', () => {
      return {
        filters: {
          is_active: 1  // Adjust fieldname if yours is different
        }
      };
    });
  }
});

