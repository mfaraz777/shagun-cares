frappe.ui.form.on("Quality Inspection Template", {
	custom_item: function (frm) {
		update_quality_inspection_template_name(frm);
	},
	custom_quality_inspection_template_type: function (frm) {
		update_quality_inspection_template_name(frm);
	},
});

function update_quality_inspection_template_name(frm) {
	if (frm.doc.custom_item && frm.doc.custom_quality_inspection_template_type) {
		frm.set_value(
			"quality_inspection_template_name",
			frm.doc.custom_item + " - " + frm.doc.custom_quality_inspection_template_type
		);
	} else {
		frm.set_value("quality_inspection_template_name", "");
	}
}

frappe.ui.form.on("Item Quality Inspection Parameter", {
	numeric(frm, cdt, cdn) {
		apply_field_permissions(frm, cdt, cdn);
	},
	specification(frm, cdt, cdn) {
		apply_field_permissions(frm, cdt, cdn);
	},
});

function apply_field_permissions(frm, cdt, cdn) {
	const row = locals[cdt][cdn];
	const grid = frm.fields_dict.item_quality_inspection_parameter?.grid;
	const grid_row = grid?.grid_rows_by_docname?.[cdn];

	if (!grid_row) return;

	const is_numeric = !!row.numeric;

	grid_row.toggle_editable("min_value", is_numeric);
	grid_row.toggle_editable("max_value", is_numeric);
	grid_row.toggle_editable("custom_unit", is_numeric);
	grid_row.toggle_editable("value", !is_numeric);

	if (!is_numeric) {
		frappe.model.set_value(cdt, cdn, "min_value", "");
		frappe.model.set_value(cdt, cdn, "max_value", "");
		frappe.model.set_value(cdt, cdn, "custom_unit", "");
	} else {
		frappe.model.set_value(cdt, cdn, "value", "");
	}
}
