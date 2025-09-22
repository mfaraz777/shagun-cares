// shagun_cares_manufacturing/public/js/supplier_quotation_comparison.js
// Copyright (c) 2016, Frappe Technologies Pvt. Ltd. and contributors
// For license information, please see license.txt

frappe.query_reports["Supplier Quotation Comparison"] = {
    filters: [
        {
            fieldtype: "Link",
            label: __("Company"),
            options: "Company",
            fieldname: "company",
            default: frappe.defaults.get_user_default("Company"),
            reqd: 1,
        },
        {
            fieldname: "from_date",
            label: __("From Date"),
            fieldtype: "Date",
            width: "80",
            reqd: 1,
            default: frappe.datetime.add_months(frappe.datetime.get_today(), -1),
        },
        {
            fieldname: "to_date",
            label: __("To Date"),
            fieldtype: "Date",
            width: "80",
            reqd: 1,
            default: frappe.datetime.get_today(),
        },
        {
            default: "",
            options: "Item",
            label: __("Item"),
            fieldname: "item_code",
            fieldtype: "Link",
            get_query: () => {
                let quote = frappe.query_report.get_filter_value("supplier_quotation");
                if (quote != "") {
                    return {
                        query: "erpnext.stock.doctype.quality_inspection.quality_inspection.item_query",
                        filters: {
                            from: "Supplier Quotation Item",
                            parent: quote,
                        },
                    };
                }
            },
        },
        {
            fieldname: "supplier",
            label: __("Supplier"),
            fieldtype: "MultiSelectList",
            options: "Supplier",
            get_data: function (txt) {
                return frappe.db.get_link_options("Supplier", txt);
            },
        },
        {
            fieldtype: "MultiSelectList",
            label: __("Supplier Quotation"),
            fieldname: "supplier_quotation",
            options: "Supplier Quotation",
            default: "",
            get_data: function (txt) {
                return frappe.db.get_link_options("Supplier Quotation", txt, { docstatus: ["<", 2] });
            },
        },
        {
            fieldtype: "Link",
            label: __("Request for Quotation"),
            options: "Request for Quotation",
            fieldname: "request_for_quotation",
            default: "",
            get_query: () => {
                return { filters: { docstatus: ["<", 2] } };
            },
        },
        {
            fieldname: "categorize_by",
            label: __("Categorize by"),
            fieldtype: "Select",
            options: [
                { label: __("Categorize by Supplier"), value: "Categorize by Supplier" },
                { label: __("Categorize by Item"), value: "Categorize by Item" },
            ],
            default: __("Categorize by Item"),
        },
        {
            fieldtype: "Check",
            label: __("Include Expired"),
            fieldname: "include_expired",
            default: 0,
        },
        {
            fieldtype: "Int",
            label: __("Price History Limit"),
            fieldname: "price_history_limit",
            default: 5,
            reqd: 0,
        },
    ],

    formatter: (value, row, column, data, default_formatter) => {
        value = default_formatter(value, row, column, data);

        if (column.fieldname === "valid_till" && data.valid_till) {
            if (frappe.datetime.get_diff(data.valid_till, frappe.datetime.nowdate()) <= 1) {
                value = `<div style="color:red">${value}</div>`;
            } else if (frappe.datetime.get_diff(data.valid_till, frappe.datetime.nowdate()) <= 7) {
                value = `<div style="color:darkorange">${value}</div>`;
            }
        }

        if (column.fieldname === "price_per_unit" && data.price_per_unit && data.min && data.min === 1) {
            value = `<div style="color:green">${value}</div>`;
        }

        if (column.fieldname === "item_code" && data.item_code) {
            value += ` <a href="#" class="view-history" data-item="${data.item_code}">[View History]</a>`;
        }

        return value;
    },

    onload: (report) => {

        if (!$("#item_price_history_container").length) {
            $(report.page.body).append('<div id="item_price_history_container" style="margin-top: 20px;"></div>');
        }

        // Create a button for setting the default supplier
        report.page.add_inner_button(
            __("Select Default Supplier"),
            () => {
                let reporter = frappe.query_reports["Supplier Quotation Comparison"];

                //Always make a new one so that the latest values get updated
                reporter.make_default_supplier_dialog(report);
            },
            __("Tools")
        );

        report.page.fields_dict.item_code.df.onchange = function () {
            report.refresh();
            let item_code = report.get_filter_value('item_code');
            let price_history_limit = report.get_filter_value('price_history_limit');
            if (price_history_limit < 1) {
                price_history_limit = 5
            }
            if (item_code) {
                frappe.call({
                    method: "shagun_cares_manufacturing.shagun_cares_manufacturing.report.item_price_history_by_supplier.item_price_history_by_supplier.execute",
                    args: {
                        filters: {
                            item_code: item_code,
                            limit: price_history_limit
                        }
                    },
                    callback: function (result) {
                        console.log("result", result.message)
                        console.log("length", result.message.length)
                        console.log("type", typeof result.message)
                        let [columns, data] = result.message;
                        let html = make_table_html(columns, data);
                        $("#item_price_history_container").html(html);
                    }
                });
            } else {
                $("#item_price_history_container").empty();
            }
        };


    },
    make_default_supplier_dialog: (report) => {
        // Get the name of the item to change
        if (!report.data) return;

        let filters = report.get_values();
        let item_code = filters.item_code;

        // Get a list of the suppliers (with a blank as well) for the user to select
        let suppliers = $.map(report.data, (row, idx) => {
            return row.supplier;
        });

        let items = [];
        report.data.forEach((d) => {
            if (!items.includes(d.item_code)) {
                items.push(d.item_code);
            }
        });

        // Create a dialog window for the user to pick their supplier
        let dialog = new frappe.ui.Dialog({
            title: __("Select Default Supplier"),
            fields: [
                {
                    reqd: 1,
                    label: "Supplier",
                    fieldtype: "Link",
                    options: "Supplier",
                    fieldname: "supplier",
                    get_query: () => {
                        return {
                            filters: {
                                name: ["in", suppliers],
                            },
                        };
                    },
                },
                {
                    reqd: 1,
                    label: "Item",
                    fieldtype: "Link",
                    options: "Item",
                    fieldname: "item_code",
                    get_query: () => {
                        return {
                            filters: {
                                name: ["in", items],
                            },
                        };
                    },
                },
            ],
        });

        dialog.set_primary_action(__("Set Default Supplier"), () => {
            let values = dialog.get_values();

            if (values) {
                // Set the default_supplier field of the appropriate Item to the selected supplier
                frappe.call({
                    method: "erpnext.buying.report.supplier_quotation_comparison.supplier_quotation_comparison.set_default_supplier",
                    args: {
                        item_code: values.item_code,
                        supplier: values.supplier,
                        company: filters.company,
                    },
                    freeze: true,
                    callback: (r) => {
                        frappe.msgprint(__("Successfully Set Supplier"));
                        dialog.hide();
                    },
                });
            }
        });
        dialog.show();
    },
};

function make_table_html(columns, data, report_instance) {
    let head = "<tr>" + columns.map(col => `<th>${col.label}</th>`).join("") + "</tr>";

    let body = data.map(row => {
        return "<tr>" + columns.map(col => {
            let val = row[col.fieldname];
            if (val == null) val = "";

            if (col.fieldtype === "Link" && val) {
                let doctype_route = col.options.replace(/\s+/g, "-").toLowerCase();
                // clickable link to open in new tab
                val = `<a href="/app/${doctype_route}/${val}" target="_blank">${val}</a>`;
            }

            else if (col.fieldtype === "Date" && val) {
                try { val = frappe.datetime.str_to_user(val); } catch (e) { }
            }
            else if (col.fieldtype === "Currency" && val !== "") {
                val = format_currency(val);
            }
            else if (col.fieldtype === "Float" && val !== "") {
                val = parseFloat(val).toFixed(2);
            }

            return `<td>${val}</td>`;
        }).join("") + "</tr>";
    }).join("");

    return `<table class="table table-bordered">${head}${body}</table>`;
}

(function () {
    let report;
    const interval = setInterval(() => {
        report = frappe.query_reports["Supplier Quotation Comparison"];
        if (!report || report._custom_init) return;
        report._custom_init = true;
        clearInterval(interval);

        // Track selected supplier for each item
        report.itemSupplierMap = {};

        // Extend onload safely
        const orig_onload = report.onload;
        report.onload = function (report_instance) {
            report._instance = report_instance;
            if (orig_onload) orig_onload(report_instance);

            // Add Finalize button only once
            if (!report_instance._finalize_btn_added) {
                report_instance.page.add_inner_button(
                    __("Finalize Supplier Quotations"),
                    () => {
                        frappe.confirm(
                            "Are you sure you want to finalize the supplier quotations? This cannot be undone.",
                            () => {
                                const selected_rows = [];
                                const seen = new Set();

                                if (!report_instance.data || !report_instance.data.length) {
                                    frappe.msgprint(__("No data available"));
                                    return;
                                }

                                report_instance.data.forEach(row => {
                                    const item = row.item_code;
                                    const supplier = report.itemSupplierMap[item];

                                    if (item && supplier && !seen.has(item)) {
                                        seen.add(item);
                                        selected_rows.push({
                                            item_code: row.item_code,
                                            supplier_quotation: row.quotation || row.supplier_quotation || null,
                                            supplier_select: row.supplier_select || null,
                                            request_for_quotation: row.request_for_quotation || null
                                        });
                                    }
                                });

                                if (!selected_rows.length) {
                                    frappe.msgprint(__("No items selected or supplier not chosen"));
                                    return;
                                }

                                frappe.call({
                                    method: "shagun_cares_manufacturing.api.supplier_quotation_custom.finalize_supplier_quotations",
                                    args: {
                                        selected_rows: selected_rows,
                                        itemSupplierMap: report.itemSupplierMap
                                    },
                                    callback: (r) => {
                                        if (!r.exc) frappe.msgprint(__("Success"));
                                    }
                                });
                            }
                        );
                    }
                );
                report_instance._finalize_btn_added = true;
            }
        };

        // Override supplier dropdown rendering
        const orig = report.formatter;
        report.formatter = function (value, row, col, data, def_fmt) {
            let val = orig ? orig(value, row, col, data, def_fmt) : def_fmt(value, row, col, data);

            if (col.fieldname === "supplier_select" && data.supplier_select_options) {
                const item = data.item_code || "";
                const suppliers = JSON.parse(data.supplier_select_options);
                const selected = report.itemSupplierMap[item] || "";

                val = `<select data-item="${item}" class="supplier-select">
                    <option value="">-- Select Supplier --</option>
                    ${suppliers.map(s => `<option value="${s}" ${s === selected ? "selected" : ""}>${s}</option>`).join("")}
                </select>`;
            }
            return val;
        };

        // Save dropdown changes
        $(document).on("change", ".supplier-select", function () {
            const item = $(this).data("item");
            const supplier = $(this).val();
            if (supplier) report.itemSupplierMap[item] = supplier;
            else delete report.itemSupplierMap[item];
        });

    }, 200);
    $(document).on("click", ".view-history", function (e) {
        e.preventDefault();
        const item = $(this).data("item");
        const report_instance = report._instance;
        console.log("Clicked view-history for item:", item, "report instance:", report_instance);
        if (item && report_instance && typeof report_instance.set_filter_value === "function" && typeof report_instance.refresh === "function") {
            report_instance.set_filter_value("item_code", "");
            report_instance.set_filter_value("item_code", item);
            report_instance.refresh();
        } else {
            console.warn("Report instance or methods missing");
        }
    });

})();
