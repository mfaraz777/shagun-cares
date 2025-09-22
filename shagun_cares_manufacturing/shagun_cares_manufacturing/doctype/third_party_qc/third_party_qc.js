frappe.ui.form.on("Third Party QC", {
	refresh: function (frm) {
		const group_name = "Action";
		if (frm.doc.status === "To Be Sent For Testing") {
			frm.add_custom_button(
				"Send for testing",
				() => {
					if (!frm.doc.source_warehouse || !frm.doc.target_warehouse) {
						frappe.msgprint(
							"Please select QC Warehouse and Third Party Warehouse before sending for testing"
						);
						return;
					}
					frappe.call({
						method: "shagun_cares_manufacturing.shagun_cares_manufacturing.doctype.third_party_qc.third_party_qc.create_and_submit_stock_entry",
						args: {
							docname: frm.doc.name,
							items: JSON.stringify(
								(frm.doc.items || []).map((row) => ({
									item_code: row.item,
									qty: row.quantity_to_be_issued,
									uom: row.unit_of_measure,
									batch_no: row.batch_no,
									qty_to_retain : row.qty_to_retain
								}))
							),
							source_warehouse: frm.doc.source_warehouse,
							target_warehouse: frm.doc.target_warehouse,
						},
						callback: function (r) {
							if (!r.exc) {
								frappe.call({
									method: "shagun_cares_manufacturing.shagun_cares_manufacturing.doctype.third_party_qc.third_party_qc.send_mail_to_laboratory",
									args: {
										docname: frm.doc.name,
									},
									callback: function (res) {
										if (!res.exc) {
											frappe.msgprint(
												"Email sent to laboratory successfully."
											);
										}
									},
								});
								frm.set_value("status", "Sent For Testing");
								frm.set_value("date_of_issue", frappe.datetime.get_today());
								frm.save().then(() => frm.refresh());
							}
						},
					});
				},
				group_name
			);
		}
		frm.add_custom_button(
			"Go to Quality Inspection",
			() => {
				frappe.call({
					method: "shagun_cares_manufacturing.shagun_cares_manufacturing.doctype.third_party_qc.third_party_qc.get_quality_inspection_links",
					args: {
						doc: frm.doc,
					},
					callback: function (r) {
						if (r.message && r.message.length > 0) {
							let item_links = r.message;

							let html = "<ul>";
							item_links.forEach((row) => {
								html += `<li><b>${row["item"]}</b>: <a href="/app/quality-inspection/${row["qi"]}" target="_blank">${row["qi"]}</a></li>`;
							});
							html += "</ul>";
							let d = new frappe.ui.Dialog({
								title: "Quality Inspections",
								fields: [
									{
										fieldtype: "HTML",
										fieldname: "links_html",
										options: html,
									},
								],
								primary_action_label: "Close",
								primary_action() {
									d.hide();
								},
							});
							d.show();
						} else {
							frappe.msgprint("No Quality Inspections Found.");
						}
					},
				});
			},
			group_name
		);
		if (frm.doc.status === "Sent For Testing") {
			frm.add_custom_button(
				"Complete Third Party QC",
				() => {
					if (!frm.doc.target_warehouse || !frm.doc.retain_warehouse) {
						frappe.msgprint(
							"Please set both Target and Retain Warehouse before completing."
						);
						return;
					}
					frappe.call({
						method: "shagun_cares_manufacturing.shagun_cares_manufacturing.doctype.third_party_qc.third_party_qc.move_stock_to_retain_warehouse",
						args: {
							docname: frm.doc.name,
							items: JSON.stringify(
								(frm.doc.items || []).map((row) => ({
									item_code: row.item,
									qty: row.quantity_to_be_issued,
									uom: row.unit_of_measure,
									batch_no: row.batch_no,
									qty_to_retain : row.qty_to_retain

								}))
							),
							source_warehouse: frm.doc.target_warehouse,
							target_warehouse: frm.doc.retain_warehouse,
							qc_warehouse: frm.doc.source_warehouse,
							purchase_receipt: frm.doc.purchase_receipt
						},
						callback: function (r) {
							if (!r.exc) {
								frappe.call({
									method: "shagun_cares_manufacturing.shagun_cares_manufacturing.doctype.third_party_qc.third_party_qc.send_mail_to_laboratory_after_receiveing",
									args: {
										docname: frm.doc.name,
									},
									callback: function (res) {
										if (!res.exc) {
											frappe.msgprint(
												"Email sent to laboratory successfully."
											);
										}
									},
								});
								frm.set_value("status", "Completed");
								frm.set_value("expected_due_date", frappe.datetime.get_today());
								frm.save().then(() => frm.refresh());
							}
						},
					});
				},
				group_name
			);
		}
		frm.add_custom_button(
			"Go to Stock Entry",
			() => {
				const purchase_receipt = frm.doc.purchase_receipt;
				if (!purchase_receipt) {
					frappe.msgprint("Please select a Purchase Receipt first.");
					return;
				}
				frappe.call({
					method: "shagun_cares_manufacturing.shagun_cares_manufacturing.doctype.third_party_qc.third_party_qc.get_stock_entry_from_pr",
					args: {
						purchase_receipt: purchase_receipt,
					},
					callback: function (r) {
						if (r.message) {
							const { doctype, name } = r.message;
							frappe.set_route("Form", doctype, name);
						} else {
							frappe.msgprint("No Stock Entry found for this Purchase Receipt.");
						}
					},
				});
			},
			group_name
		);
	},
	onload: function (frm) {
		if (frm.doc.status === "Completed") {
			frm.disable_form();
		}
		if (frm.doc.status === "Sent For Testing") {
			frm.fields_dict["Third Party QC Item"].grid.grid_rows.forEach((row) => {
				row.toggle_editable("quantity_to_be_issued", false);
			});
			frm.set_df_property("testing_laboratory", "read_only", 1);
			frm.set_df_property("purchase_receipt", "read_only", 1);
			frm.set_df_property("source_warehouse", "read_only", 1);
			frm.set_df_property("target_warehouse", "read_only", 1);
			frm.set_df_property("retain_warehouse", "read_only", 1);
		}

		frm.fields_dict["items"].grid.get_field("item").get_query = function (doc, cdt, cdn) {
			return {
				filters: {
					custom_is_third_party_test_report_required: 1,
				},
			};
		};

		frm.fields_dict["items"].grid.get_field("batch_no").get_query = function (doc, cdt, cdn) {
			let row = locals[cdt][cdn];
			return {
				filters: {
					item: row.item || "",
				},
			};
		};

		frm.set_query("testing_laboratory", () => ({
			filters: {
				supplier_group: "Testing Laboratory",
			},
		}));
	},
	purchase_receipt: function (frm) {
		if (!frm.doc.purchase_receipt) return;
		frappe.call({
			method: "shagun_cares_manufacturing.shagun_cares_manufacturing.doctype.third_party_qc.third_party_qc.get_items_from_pr",
			args: {
				pr_doc_name: frm.doc.purchase_receipt,
			},
			callback: function (r) {
				if (r.message) {
					frm.clear_table("items");
					r.message.forEach((item) => {
						let child = frm.add_child("items");
						child.item = item.item;
						child.batch_no = item.batch_no;
						child.quantity_received = item.quantity_received;
						child.quantity_to_be_issued = item.quantity_to_be_issued;
						child.unit_of_measure = item.unit_of_measure;
						child.remarks = item.remarks;
					});
					frm.refresh_field("items");
				}
			},
		});
	},
});

frappe.ui.form.on("Third Party QC Item", {
	quantity_to_be_issued: update_remaining_qty,
	qty_to_retain: update_remaining_qty,
});

function update_remaining_qty(frm, cdt, cdn) {
	let row = locals[cdt][cdn];

	let quantity_to_be_issued = parseFloat(row.quantity_to_be_issued) || 0;
	let qty_to_retain = parseFloat(row.qty_to_retain) || 0;
	let remaining_qty = quantity_to_be_issued - qty_to_retain;

	frappe.model.set_value(cdt, cdn, "remaining_qty", remaining_qty);
}
