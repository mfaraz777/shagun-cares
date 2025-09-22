frappe.ready(() => {
	console.log("Order page ready");

	// Show preview text when a file is selected
	$(".file-input").on("change", function () {
		const file = this.files[0];
		const previewId = "#preview_" + $(this).attr("id");
		if (file) {
			$(previewId).text(`Selected: ${file.name}`);
		} else {
			$(previewId).text("");
		}
	});
});

function dispatchOrder() {
	frappe.confirm(
		"Are you sure you want to dispatch the selected items? This action cannot be undone.",
		() => {
			const po = window.purchaseOrderDoc;
			let selected_items = [];

			// Collect selected items
			$("input[name='selected_items']:checked").each(function () {
				selected_items.push($(this).data("row-name"));
			});

			// ✅ Validation: at least one item
			if (!selected_items.length) {
				frappe.msgprint(__("Please select at least one item to dispatch."));
				return;
			}

			// ✅ Validation: courier service & tracking id
			const courier = $("#courierService").val()?.trim();
			const tracking = $("#trackingId").val()?.trim();
			if (!courier || !tracking) {
				frappe.msgprint(__("Courier Service and Tracking ID are mandatory."));
				return;
			}

			// ✅ Validation: invoice number & invoice date
			const invoiceNumber = $("#invoiceNumber").val()?.trim();
			const invoiceDate = $("#invoiceDate").val()?.trim();
			if (!invoiceNumber || parseInt(invoiceNumber) <= 0) {
				frappe.msgprint(__("Invoice Number is mandatory and must be greater than 0."));
				return;
			}
			if (!invoiceDate) {
				frappe.msgprint(__("Invoice Date is mandatory."));
				return;
			}

			// ✅ Validation: supplier invoice
			const supplierInvoice = $("#custom_supplier_invoice")[0].files[0];
			if (!supplierInvoice) {
				frappe.msgprint(__("Please upload the Supplier Invoice."));
				return;
			}

			// ✅ Validation: test report + dispatch qty for each selected item
			for (let row of selected_items) {
				// Check test report
				const fileInput = $(`input[name='test_report_${row}']`)[0];
				if (!fileInput || !fileInput.files.length) {
					frappe.msgprint(
						__("Please upload a Test Report for all selected items.")
					);
					return;
				}

				// ✅ Check dispatch qty
				const qtyInput = $(`input[name='dispatch_qty_${row}']`);
				const qtyVal = parseFloat(qtyInput.val());
				if (!qtyVal || qtyVal <= 0) {
					frappe.msgprint(
						__("Please enter a valid Dispatch Qty for all selected items.")
					);
					return;
				}
			}

			// Collect other inputs
			const notes = $("#notesField").val()?.trim() || "";
			const anyOtherDoc = $("#custom_any_other_supporing_document")[0]?.files[0];

			// Prepare FormData (for files + metadata)
			const formData = new FormData();
			formData.append("purchase_order", po.name);
			formData.append("doctype", po.doctype);
			formData.append("notes", notes);
			formData.append("courier", courier);
			formData.append("tracking", tracking);
			formData.append("selected_items", JSON.stringify(selected_items));
			formData.append("invoice_number", invoiceNumber);
			formData.append("invoice_date", invoiceDate);

			formData.append("supplier_invoice", supplierInvoice);
			if (anyOtherDoc) formData.append("other_doc", anyOtherDoc);

			// Add test reports + dispatch qty per item
			for (let row of selected_items) {
				const fileInput = $(`input[name='test_report_${row}']`)[0];
				formData.append(`test_report_${row}`, fileInput.files[0]);

				const qtyInput = $(`input[name='dispatch_qty_${row}']`);
				const qtyVal = parseFloat(qtyInput.val());
				formData.append(`dispatch_qty_${row}`, qtyVal);
			}

			// ✅ Call backend
			$.ajax({
				url: "/api/method/shagun_cares_manufacturing.api.custom_purchase_order.purchase_order_dispatch",
				type: "POST",
				data: formData,
				contentType: false,
				processData: false,
				headers: { "X-Frappe-CSRF-Token": frappe.csrf_token },
				success: function (r) {
					if (r && r.message && r.message.status === "success") {
						frappe.msgprint(__("Order dispatched successfully."), () => {
							location.reload();
						});
					} else {
						frappe.msgprint(__("Something went wrong while dispatching."));
					}
				},
				error: function (xhr, status, error) {
					console.error(error);
					frappe.msgprint(__("Failed to dispatch order. Please try again."));
				},
			});
		})
}
