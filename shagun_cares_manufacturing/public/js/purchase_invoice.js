frappe.ui.form.on("Purchase Invoice", {
	onload: function (frm) {
		frm.doc.items.forEach((row) => {
			if (!row.custom_invoice_quantity || row.custom_invoice_quantity == 0) {
				if (row.purchase_receipt && row.item_code) {
					frappe.call({
						method: "shagun_cares_manufacturing.api.custom_purchase_invoice.get_invoice_quantity",
						args: {
							purchase_receipt: row.purchase_receipt,
							item_name: row.item_code,
						},
						callback: function (r) {
							if (r.message) {
								frappe.model.set_value(
									row.doctype,
									row.name,
									"custom_invoice_quantity",
									r.message
								);
							}
						},
					});
				}
			}
		});
		if (frm.doc.is_return == 1) {
			frm.doc.items.forEach((row) => {
				if (!row.custom_receipt_quantity || row.custom_receipt_quantity == 0) {
					if (row.purchase_order && row.item_code) {
						frappe.call({
							method: "shagun_cares_manufacturing.api.custom_purchase_receipt.get_invoice_quantity",
							args: {
								purchase_order: row.purchase_order,
								item_name: row.item_code,
							},
							callback: function (r) {
								if (r.message) {
									frappe.model.set_value(
										row.doctype,
										row.name,
										"custom_invoice_quantity",
										r.message
									);
								}
							},
						});
					}
				}
			});
		}
	},
	before_submit: function (frm) {

        if (frm.doc.is_return)
            return

		frappe.validated = false;

		let debit_items = frm.doc.items.filter((row) => row.custom_invoice_quantity > row.qty);

		if (debit_items.length === 0) {
			frappe.validated = true;
			return;
		}

		let first = new frappe.ui.Dialog({
			title: "Do you want to create a Debit Note?",
			fields: [
				{
					fieldtype: "HTML",
					fieldname: "note_message",
					options:
						"<p>Quantity received for some items is less than the invoice quantity.</p>",
				},
			],
			primary_action_label: "Yes",
			secondary_action_label: "No",
			primary_action() {
				first.hide();

				let second = new frappe.ui.Dialog({
					title: "Select items for Debit Note",
					fields: [
						{
							fieldtype: "Table",
							fieldname: "debit_items",
							label: "Items",
							cannot_add_rows: true,
							cannot_delete_rows: true,
							in_place_edit: false,
							fields: [
								{
									fieldtype: "Data",
									fieldname: "item_code",
									label: "Item Code",
									read_only: 1,
									in_list_view: 1,
								},
								{
									fieldtype: "Float",
									fieldname: "qty",
									label: "Qty Received",
									read_only: 1,
									in_list_view: 1,
								},
								{
									fieldtype: "Float",
									fieldname: "custom_invoice_quantity",
									label: "Invoice Quantity",
									read_only: 1,
									in_list_view: 1,
								},
								{
									fieldtype: "Check",
									fieldname: "custom_create_debit_note",
									label: "Create Debit",
									in_list_view: 1,
								},
							],
						},
					],
					primary_action_label: "Submit Invoice and Create Debit Note",
					primary_action(values) {
						let selected_items = (values.debit_items || []).filter(
							(row) => row.custom_create_debit_note
						);

						if (selected_items.length === 0) {
							frappe.msgprint("Please select at least one item for the Debit Note.");
							return;
						}

						frm.doc.items.forEach((row) => {
							let match = selected_items.find((r) => r.item_code === row.item_code);
							if (match) row.custom_create_debit_note = 1;
						});

						second.hide();
						frappe.validated = true;
						frm.save("Submit");
					},
				});

				second.fields_dict.debit_items.df.data = debit_items.map((row) => ({
					item_code: row.item_code,
					qty: row.qty,
					custom_invoice_quantity: row.custom_invoice_quantity,
					custom_create_debit_note: 0,
				}));
				second.fields_dict.debit_items.grid.refresh();
				second.show();
			},
		});

		first.set_secondary_action(() => {
			first.hide();
			frappe.validated = true;
			frm.save("Submit");
		});

		first.show();
	},
});
