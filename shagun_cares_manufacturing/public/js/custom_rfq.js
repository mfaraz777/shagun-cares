frappe.ready(() => {
	if (typeof rfq === "function") {
		const OriginalRFQ = rfq;

		window.rfq = class CustomRFQ extends OriginalRFQ {
			constructor(...args) {
				super(...args);
				this.custom_supporting_document();
				this.expected_delivery_date();
				this.expected_schedule_date();
			}

			expected_delivery_date() {
				$(".terms").on("change", "#custom_expected_delivery_date", function () {
					if (typeof doc !== "undefined") {
						doc.custom_expected_delivery_date = $(this).val();
					}
				});	
			}

			custom_supporting_document() {
				$(".terms").on("change", "#custom_supporting_document", function () {
					if (typeof doc === "undefined") return;

					const fileInput = this;
					const file = fileInput.files[0];
					if (!file) return;

					const formData = new FormData();
					formData.append("file", file);
					formData.append("doctype", "Request for Quotation");
					formData.append("docname", doc.name);
					formData.append("fieldname", "custom_supporting_document");
					formData.append("is_private", "1");

					fetch("/api/method/upload_file", {
						method: "POST",
						headers: {
							"X-Frappe-CSRF-Token": frappe.csrf_token,
						},
						body: formData,
					})
						.then((response) => response.json())
						.then((r) => {
							if (r.message && r.message.file_url) {
								doc.custom_supporting_document = r.message.file_url;
							} else {
								console.error("Upload failed");
							}
						})
						.catch((err) => {
							console.error("Upload error");
						});
				});
			}

			expected_schedule_date() {
				$(".rfq-items").on("change", ".rfq-date", function () {
					if (typeof doc === "undefined") return;

					const idx = $(this).data("idx");
					const value = $(this).val();
					const item = doc.items.find((row) => row.idx === idx);
					if (item) {
						item.schedule_date = value;
					}
				});
			}
		};
	} else {
		console.warn("rfq class not found — cannot override");
	}
});
