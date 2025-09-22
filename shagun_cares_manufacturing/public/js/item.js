frappe.ui.form.on("Item", {

	item_group: function (frm) {
		frm.set_value("custom_category", null);
		frm.set_value("custom_sub_category", null);

	},

	custom_is_incoming_inspection_required: function(frm) {
		toggle_incoming_quality_inspection(frm);
	},

	custom_is_supplier_test_report_required: function (frm) {
		toggle_supplier_test_report(frm);
		toggle_incoming_quality_inspection(frm);
	},

	custom_is_third_party_test_report_required: function (frm) {
		toggle_third_party_test_report(frm);
		toggle_incoming_quality_inspection(frm);
	},

	onload: function (frm) {

		set_custom_category_get_query(frm);
		set_custom_material_group_get_query(frm);
		set_custom_sub_category_get_query(frm);
		set_quality_inspection_template_filters(frm);
	},

	refresh: function (frm) {
		set_custom_category_get_query(frm);
		set_custom_material_group_get_query(frm);
		set_custom_sub_category_get_query(frm);
		set_quality_inspection_template_filters(frm);
	},
});

function toggle_incoming_quality_inspection(frm) {
    var checked = frm.doc.custom_is_incoming_inspection_required;
	frm.set_df_property("quality_inspection_template", "reqd", checked ? true : false);
	frm.set_df_property("quality_inspection_template", "hidden", checked ? false : true);
	if (!checked) {
		frm.set_value("quality_inspection_template", null);
	}
}


function toggle_supplier_test_report(frm) {
	var checked = frm.doc.custom_is_supplier_test_report_required;
	frm.set_df_property("custom_supplier_test_report", "reqd", checked ? true : false);
	frm.set_df_property("custom_supplier_test_report", "hidden", checked ? false : true);
	if (!checked) {
		frm.set_value("custom_supplier_test_report", null);
	}
}

function toggle_third_party_test_report(frm) {
	var checked = frm.doc.custom_is_third_party_test_report_required;
	frm.set_df_property("custom_third_party_test_report", "reqd", checked ? true : false);
	frm.set_df_property("custom_third_party_test_report", "hidden", checked ? false : true);
	if (!checked) {
		frm.set_value("custom_third_party_test_report", null);
	}
}

function set_custom_category_get_query(frm) {
	frm.set_query("custom_category", function () {
		return {
			filters: {
				is_active: true,
				item_group: frm.doc.item_group,
			},
		};
	});
}

function set_custom_material_group_get_query(frm) {
	frm.set_query("custom_material_group", function () {
		return {
			filters: {
				category: frm.doc.custom_category,
			},
		};
	});
}

function set_custom_sub_category_get_query(frm) {
	frm.set_query("custom_sub_category", function () {
		return {
			filters: {
				is_active: true,
				category: frm.doc.custom_category,
			},
		};
	});
}

function set_quality_inspection_template_filters(frm) {

	frm.set_query("quality_inspection_template", function () {
		return {
			filters: {
				custom_quality_inspection_template_type: "Incoming Inspection Report",
			},
		};
	});
	frm.set_query("custom_supplier_test_report", function () {
		return {
			filters: {
				custom_quality_inspection_template_type: "Supplier QC Report",
			},
		};
	});

	frm.set_query("custom_third_party_test_report", function () {
		return {
			filters: {
				custom_quality_inspection_template_type: "Third Party test Report",
			},
		};
	});
}