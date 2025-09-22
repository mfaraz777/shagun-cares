frappe.ui.form.on("Quality Inspection", {
	refresh: function (frm) {
		set_status(frm);
		hide_unhide_qc_fields(frm);
		read_only_status(frm);
	},

	onload: function (frm) {
		set_status(frm);
		hide_unhide_qc_fields(frm);
		get_third_party_qc_doc(frm);
		read_only_status(frm);
		fetch_template_name(frm);
	},

	item_code: function (frm) {
		fetch_template_name(frm);
		set_status(frm);
		hide_unhide_qc_fields(frm);
		read_only_status(frm);
	},

	custom_supplier_quality_inspection_template: function (frm) {
		set_supplier_template(frm);
	},

	custom_third_party_quality_inspection_template: function (frm) {
		set_third_party_template(frm);
	},

	custom_incoming_quality_inspection_status: function (frm) {
		read_only_status(frm);
	},

	custom_supplier_quality_inspection_status: function (frm) {
		read_only_status(frm);
	},
});

function hide_unhide_qc_fields(frm) {
	frm.set_df_property(
		"custom_supplier_quality_inspection_template",
		"hidden",
		!frm.doc.custom_is_supplier_test_report_required
	);
	frm.set_df_property(
		"custom_supplier_qc_manual_inspection",
		"hidden",
		!frm.doc.custom_is_supplier_test_report_required
	);
	frm.set_df_property(
		"custom_supplier_quality_inspection_reading",
		"hidden",
		!frm.doc.custom_is_supplier_test_report_required
	);
	frm.set_df_property(
		"custom_supplier_quality_inspection_status",
		"hidden",
		!frm.doc.custom_is_supplier_test_report_required
	);

	frm.set_df_property(
		"custom_third_party_quality_inspection_template",
		"hidden",
		!frm.doc.custom_is_third_party_test_report_required
	);
	frm.set_df_property(
		"custom_third_party_qc_manual_inspection",
		"hidden",
		!frm.doc.custom_is_third_party_test_report_required
	);
	frm.set_df_property(
		"custom_third_party_quality_inspection_reading",
		"hidden",
		!frm.doc.custom_is_third_party_test_report_required
	);
	frm.set_df_property(
		"custom_third_party_quality_inspection_status",
		"hidden",
		!frm.doc.custom_is_third_party_test_report_required
	);
	frm.set_df_property(
		"custom_third_party_qc",
		"hidden",
		!frm.doc.custom_is_third_party_test_report_required
	);
	frm.set_df_property(
		"custom_third_party_qc_status",
		"hidden",
		!frm.doc.custom_is_third_party_test_report_required
	);
	frm.set_df_property(
		"quality_inspection_template",
		"hidden",
		!frm.doc.custom_is_incoming_inspection_required
	);
	frm.set_df_property(
		"manual_inspection",
		"hidden",
		!frm.doc.custom_is_incoming_inspection_required
	);
	frm.set_df_property("readings", "hidden", !frm.doc.custom_is_incoming_inspection_required);
	frm.set_df_property(
		"custom_incoming_quality_inspection_status",
		"hidden",
		!frm.doc.custom_is_incoming_inspection_required
	);
}

function set_status(frm) {
	supplier_checked = frm.doc.custom_is_supplier_test_report_required;
	if (supplier_checked) {
	} else {
		frm.doc.custom_supplier_quality_inspection_status = "Accepted";
	}

	incoming_checked = frm.doc.custom_is_incoming_inspection_required;
	if (incoming_checked) {
	} else {
		frm.doc.custom_incoming_quality_inspection_status = "Accepted";
	}

	third_party_checked = frm.doc.custom_is_third_party_test_report_required;
	if (third_party_checked) {
	} else {
		frm.doc.custom_third_party_quality_inspection_status = "Accepted";
		frm.doc.custom_third_party_qc_status = "Completed";
	}
}

function read_only_status(frm) {
	if (
		frm.doc.custom_supplier_quality_inspection_status == "Rejected" ||
		frm.doc.custom_supplier_quality_inspection_status == "Pending"
	) {
		frm.set_df_property("quality_inspection_template", "read_only", 1);
		frm.set_df_property("manual_inspection", "read_only", 1);
		frm.set_df_property("readings", "read_only", 1);
		frm.set_df_property("custom_incoming_quality_inspection_status", "read_only", 1);

		frm.set_df_property("custom_third_party_quality_inspection_template", "read_only", 1);
		frm.set_df_property("custom_third_party_qc_manual_inspection", "read_only", 1);
		frm.set_df_property("custom_third_party_quality_inspection_reading", "read_only", 1);
		frm.set_df_property("custom_third_party_quality_inspection_status", "read_only", 1);
	} else {
		frm.set_df_property("quality_inspection_template", "read_only", 0);
		frm.set_df_property("manual_inspection", "read_only", 0);
		frm.set_df_property("readings", "read_only", 0);
		frm.set_df_property("custom_incoming_quality_inspection_status", "read_only", 0);
		if (
			frm.doc.custom_incoming_quality_inspection_status == "Accepted" &&
			frm.doc.custom_third_party_qc_status == "Completed"
		) {
			frm.set_df_property("custom_third_party_quality_inspection_template", "read_only", 0);
			frm.set_df_property("custom_third_party_qc_manual_inspection", "read_only", 0);
			frm.set_df_property("custom_third_party_quality_inspection_reading", "read_only", 0);
			frm.set_df_property("custom_third_party_quality_inspection_status", "read_only", 0);
		} else {
			frm.set_df_property("custom_third_party_quality_inspection_template", "read_only", 1);
			frm.set_df_property("custom_third_party_qc_manual_inspection", "read_only", 1);
			frm.set_df_property("custom_third_party_quality_inspection_reading", "read_only", 1);
			frm.set_df_property("custom_third_party_quality_inspection_status", "read_only", 1);
		}
	}
}

function fetch_template_name(frm) {
	if (
		frm.doc.item_code &&
		!frm.doc.custom_supplier_quality_inspection_template &&
		frm.doc.custom_is_supplier_test_report_required
	) {
		frm.set_value("custom_supplier_quality_inspection_status", "Pending");
		frappe.call({
			method: "shagun_cares_manufacturing.overrides.custom_quality_inspection.get_custom_supplier_quality_inspection_template",
			args: {
				doc: JSON.stringify(frm.doc),
			},
			callback: function (r) {
				if (!r.exc && r.message) {
					frm.set_value("custom_supplier_quality_inspection_template", r.message || "");
					refresh_field("custom_supplier_quality_inspection_template");
				}
			},
		});
	}

	if (
		frm.doc.item_code &&
		!frm.doc.custom_third_party_quality_inspection_template &&
		frm.doc.custom_is_third_party_test_report_required
	) {
		frm.set_value("custom_third_party_quality_inspection_status", "Pending");
		frappe.call({
			method: "shagun_cares_manufacturing.overrides.custom_quality_inspection.get_custom_third_party_quality_inspection_template",
			args: {
				doc: JSON.stringify(frm.doc),
			},
			callback: function (r) {
				if (!r.exc && r.message) {
					frm.set_value(
						"custom_third_party_quality_inspection_template",
						r.message || ""
					);
					refresh_field("custom_third_party_quality_inspection_template");
				}
			},
		});
	}
}

function set_supplier_template(frm) {
	if (frm.doc.custom_supplier_quality_inspection_template) {
		frappe.call({
			method: "shagun_cares_manufacturing.overrides.custom_quality_inspection.get_supplier_quality_inspection_template_details",
			args: {
				doc: JSON.stringify(frm.doc),
			},
			callback: function (r) {
				if (!r.exc && r.message) {
					frm.set_value(
						"custom_supplier_quality_inspection_reading",
						r.message.readings || []
					);
					refresh_field("custom_supplier_quality_inspection_reading");
				}
			},
		});
	}
}

function set_third_party_template(frm) {
	if (frm.doc.custom_third_party_quality_inspection_template) {
		frappe.call({
			method: "shagun_cares_manufacturing.overrides.custom_quality_inspection.get_third_party_inspection_template_details",
			args: {
				doc: JSON.stringify(frm.doc),
			},
			callback: function (r) {
				if (!r.exc && r.message) {
					frm.set_value(
						"custom_third_party_quality_inspection_reading",
						r.message.readings || []
					);
					refresh_field("custom_third_party_quality_inspection_reading");
				}
			},
		});
	}
}

function get_third_party_qc_doc(frm) {
	if (frm.doc.docstatus === 0) {
		frappe.call({
			method: "shagun_cares_manufacturing.overrides.custom_quality_inspection.get_third_party_qc_doc",
			args: {
				inspection_type: frm.doc.inspection_type || "",
				reference_type: frm.doc.reference_type || "",
				reference_name: frm.doc.reference_name || "",
				item_code: frm.doc.item_code || "",
			},
			callback: function (r) {
				if (
					frm.doc.inspection_type === "Incoming" &&
					frm.doc.reference_type === "Stock Entry" &&
					frm.doc.custom_is_third_party_test_report_required
				) {
					if (!r.exc && !r.message) {
						frm.set_value("custom_third_party_qc", "");
						frm.set_value(
							"custom_third_party_qc_status",
							"Third Party QC not created"
						);
					} else if (!r.exc && r.message) {
						if (
							r.message.name != frm.doc.custom_third_party_qc ||
							r.message.status != frm.doc.custom_third_party_qc_status
						) {
							frm.set_value("custom_third_party_qc", r.message.name || "");
							frm.set_value("custom_third_party_qc_status", r.message.status || "");
						}
					}
				} else {
					if (frm.doc.custom_third_party_qc_status != "Completed") {
						frm.set_value("custom_third_party_qc_status", "Completed");
					}
				}
			},
		});
	}
}
