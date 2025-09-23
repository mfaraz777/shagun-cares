frappe.ui.form.on("Purchase Receipt", {
	onload: function (frm) {
		console.log("hi");
		frm.doc.items.forEach((row) => {
			if (!row.custom_invoice_quantity || row.custom_invoice_quantity == 0) {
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
		if (
			(!frm.doc.custom_supplier_invoice_number || !frm.doc.custom_supplier_invoice_date) &&
			frm.doc.items &&
			frm.doc.items.length > 0
		) {
			frappe.call({
				method: "shagun_cares_manufacturing.api.custom_purchase_receipt.get_invoice_details",
				args: {
					purchase_order: frm.doc.items[0].purchase_order,
					item_code: frm.doc.items[0].item_code,
				},
				callback: function (r) {
					if (r.message) {
						if (r.message.invoice_number && !frm.doc.custom_supplier_invoice_number) {
							frm.set_value(
								'custom_supplier_invoice_number',
								r.message.invoice_number
							);
						}
						if (r.message.invoice_date && !frm.doc.custom_supplier_invoice_date) {
							frm.set_value('custom_supplier_invoice_date', r.message.invoice_date);
						}
					}
				},
			});
		}
	},
	refresh: function (frm) {
		if (frm.doc.docstatus === 1) {
			frm.add_custom_button(
				"Go to Quality Inspection",
				function () {
					fetch_and_show_qi_links(frm);
				},
				"View"
			);

			frm.add_custom_button(
				"Third Party QC",
				function () {
					frappe.call({
						method: "frappe.client.get_list",
						args: {
							doctype: "Third Party QC",
							filters: {
								purchase_receipt: frm.doc.name,
							},
							fields: ["name", "status"],
							limit_page_length: 500,
						},
						callback: function (r) {
							if (r.message.length > 0) {
								const qc_list = r.message;
								let html = `<p>Existing Third Party QC documents:</p><ul>`;
								qc_list.forEach((qc) => {
									html += `<li><a href="/app/third-party-qc/${
										qc.name
									}" target="_blank">${qc.name}</a> (${
										qc.status || "No Status"
									})</li>`;
								});
								html += `</ul>`;

								frappe.msgprint({
									title: "Third Party QC Documents Found",
									indicator: "green",
									message: html,
								});
							} else {
								frappe.new_doc("Third Party QC", {
									purchase_receipt: frm.doc.name,
								});
							}
						},
					});
				},
				"Create"
			);
		}
	},
	custom_target_warehouse_after_qc(frm) {
		frm.doc.items.forEach((row) => {
			frappe.model.set_value(
				row.doctype,
				row.name,
				"custom_target_warehouse_after_qc",
				frm.doc.custom_target_warehouse_after_qc
			);
		});
	},

	set_warehouse(frm) {
		frm.doc.items.forEach((row) => {
			frappe.model.set_value(row.doctype, row.name, "warehouse", frm.doc.set_warehouse);
		});
	},
});

function fetch_and_show_qi_links(frm) {
	frappe.call({
		method: "shagun_cares_manufacturing.api.custom_purchase_receipt.get_quality_inspection_links",
		args: {
			purchase_receipt: frm.doc.name,
		},
		callback: function (r) {
			if (!r.message || r.message.length === 0) {
				frappe.msgprint("No items or Quality Inspection data found.");
				return;
			}

			const data = r.message;

			// Build table HTML
			let html = `
                <table class="table table-bordered">
                    <thead>
                        <tr>
                            <th>Item Code</th>
                            <th>Quality Inspection Link</th>
                        </tr>
                    </thead>
                    <tbody>
            `;

			data.forEach((row) => {
				const link = row.quality_inspection
					? `<a href="${row.quality_inspection}" target="_blank">Go to Quality Inspection</a>`
					: `<span class="text-muted">Not Found</span>`;

				html += `
        <tr>
            <td>${frappe.utils.escape_html(row.item_code)}</td>
            <td>${link}</td>
        </tr>
    `;
			});

			html += `</tbody></table>`;

			// Show dialog
			const dialog = new frappe.ui.Dialog({
				title: "Quality Inspection of Items",
				fields: [
					{
						fieldtype: "HTML",
						fieldname: "qi_table",
						options: html,
					},
				],
				size: "large",
			});

			dialog.show();
		},
	});
}
