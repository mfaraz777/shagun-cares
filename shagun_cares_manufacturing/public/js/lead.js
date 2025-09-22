frappe.ui.form.on("Lead", {
	refresh: function (frm) {
		let roles = frappe.user_roles || [];
		console.log("User Roles:", roles);
		if (roles.includes("System Manager") || roles.includes("Shagun Cares Admin")) {
			return;
		}
		if (!frm.doc.creation) {
			return;
		}
		let created_time = new Date(frm.doc.creation);
		let one_hour_later = new Date(created_time.getTime() + 60 * 60 * 1000); // Add 1 hour in milliseconds
		let current_time = new Date();
		if (current_time > one_hour_later) {
			frm.disable_form();
		}
	},
});
