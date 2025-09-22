frappe.ui.form.on("Material Request", {
    onload: function(frm) {
        if (frm.doc.material_request_type === 'Purchase') {
            frm.toggle_display('set_warehouse', false);
        }
    },
    set_warehouse : function(frm){
        if (frm.doc.material_request_type === 'Purchase') {
            frm.toggle_display('set_warehouse', false);
            frm.set_value('set_warehouse', '')
        } else {
            frm.toggle_display('set_warehouse', true);
        }
    }
})