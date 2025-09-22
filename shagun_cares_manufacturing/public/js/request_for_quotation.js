frappe.ui.form.on("Request for Quotation", {
    onload: function (frm) {
        if (frm.doc.items && frm.doc.items.length > 0 &&
            (!frm.doc.custom_item_supplier || frm.doc.custom_item_supplier.length === 0)) {
            frm.doc.items.forEach(item => {
                populate_item_supplier_mapping(frm, item.item_code);
            });
        }
        if (frm.doc.items && frm.doc.items.length > 0 &&
            (!frm.doc.suppliers || frm.doc.suppliers.length === 0)) {
            frm.doc.items.forEach(item => {
                populate_suppliers(frm, item.item_code);
            });
        }
    },
    // before_items_remove: function (frm, cdt, cdn) {
    //     console.log("Item row removed");

    //     // Keep only suppliers for items that still exist
    //     let item_codes = frm.doc.items.map(i => i.item_code);
    //     frm.doc.custom_item_supplier = frm.doc.custom_item_supplier.filter(supplier_row =>
    //         item_codes.includes(supplier_row.item_code)
    //     );
    //     frm.refresh_field("custom_item_supplier");
    // }
});


frappe.ui.form.on('Request for Quotation Item', {
    item_code: function (frm, cdt, cdn) {
        let row = locals[cdt][cdn];
        console.log("Item code changed:", row.item_code);
        if (row.item_code) {
            populate_item_supplier_mapping(frm, row.item_code);
        }
    }
});

function populate_item_supplier_mapping(frm, item_code) {
    if (!item_code) return;

    frappe.call({
        method: "shagun_cares_manufacturing.api.custom_request_for_quotation.get_supplier",
        args: { item_code },
        callback: function (r) {
            if (r.message && r.message.length > 0) {
                r.message.forEach(supplier => {
                    let exists = frm.doc.custom_item_supplier.some(row =>
                        row.item_code === item_code && row.supplier === supplier.supplier
                    );
                    if (!exists) {
                        let child = frm.add_child("custom_item_supplier");
                        child.item_code = item_code;
                        child.supplier = supplier.supplier;
                        child.contact = supplier.contact;
                        child.email_id = supplier.email_id;
                        child.send_email = 1;
                    }
                });
                frm.refresh_field("custom_item_supplier");
            }
        }
    });
}

function populate_suppliers(frm, item_code) {
    console.log("Populate suppliers called")
    if (!item_code) return;

    frappe.call({
        method: "shagun_cares_manufacturing.api.custom_request_for_quotation.get_supplier",
        args: { item_code },
        callback: function (r) {
            console.log(r.message)
            if (r.message && r.message.length > 0) {
                r.message.forEach(supplier_row => {
                    let exists = frm.doc.suppliers.some(row =>
                        row.supplier === supplier_row.supplier
                    );
                    if (!exists) {
                        console.log('adding supplier child')
                        let child = frm.add_child("suppliers");
                        child.supplier = supplier_row.supplier;
                        child.contact = supplier_row.contact;
                        child.email_id = supplier_row.email_id;
                        child.send_email = 1;
                    }
                });
                frm.refresh_field("suppliers");
            }
        }
    });
}
