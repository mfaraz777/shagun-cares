frappe.ui.form.on('User', {
    refresh: function(frm) {
        if (frappe.session.user !== "Administrator") {
            frm.set_df_property("block_modules", "hidden", 1);
        } else {
            frm.set_df_property("block_modules", "hidden", 0);
        }
    }
});