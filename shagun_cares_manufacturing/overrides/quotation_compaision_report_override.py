from collections import defaultdict

import frappe
from frappe import _
from frappe.utils import cint, flt

import erpnext.buying.report.supplier_quotation_comparison.supplier_quotation_comparison as supplier_quotation_comparison_module
from datetime import datetime, date
from urllib.parse import quote, urlencode


def get_data(filters):
    sq = frappe.qb.DocType("Supplier Quotation")
    sq_item = frappe.qb.DocType("Supplier Quotation Item")

    query = (
        frappe.qb.from_(sq_item)
        .from_(sq)
        .select(
            sq_item.parent,
            sq_item.item_code,
            sq_item.qty,
            sq.currency,
            sq_item.stock_qty,
            sq_item.amount,
            sq_item.base_rate,
            sq_item.base_amount,
            sq.price_list_currency,
            sq_item.uom,
            sq_item.stock_uom,
            sq_item.request_for_quotation,
            sq_item.lead_time_days,
            sq.supplier.as_("supplier_name"),
            sq.valid_till,
            sq_item.expected_delivery_date
        )
        .where(
            (sq_item.parent == sq.name)
            & (sq_item.docstatus < 2)
            & (sq.company == filters.get("company"))
            & (
                sq.transaction_date.between(
                    filters.get("from_date"), filters.get("to_date")
                )
            )
        )
        .orderby(sq.transaction_date, sq_item.item_code)
    )

    if filters.get("item_code"):
        query = query.where(sq_item.item_code == filters.get("item_code"))

    if filters.get("supplier_quotation"):
        query = query.where(sq_item.parent.isin(filters.get("supplier_quotation")))

    if filters.get("request_for_quotation"):
        query = query.where(
            sq_item.request_for_quotation == filters.get("request_for_quotation")
        )

    if filters.get("supplier"):
        query = query.where(sq.supplier.isin(filters.get("supplier")))

    if not filters.get("include_expired"):
        query = query.where(sq.status != "Expired")

    supplier_quotation_data = query.run(as_dict=True)

    return supplier_quotation_data


def prepare_data(supplier_quotation_data, filters):
    out, groups, qty_list, suppliers, chart_data = [], [], [], [], []
    group_wise_map = defaultdict(list)
    supplier_qty_price_map = {}

    group_by_field = (
        "supplier_name"
        if filters.get("categorize_by") == "Categorize by Supplier"
        else "item_code"
    )
    float_precision = cint(frappe.db.get_default("float_precision")) or 2

    for data in supplier_quotation_data:
        group = data.get(group_by_field)  # get item or supplier value for this row

        row = {
            "item_code": (
                "" if group_by_field == "item_code" else data.get("item_code")
            ),  # leave blank if group by field
            "supplier_name": (
                "" if group_by_field == "supplier_name" else data.get("supplier_name")
            ),
            "quotation": data.get("parent"),
            "qty": data.get("qty"),
            "price": flt(data.get("amount"), float_precision),
            "uom": data.get("uom"),
            "price_list_currency": data.get("price_list_currency"),
            "currency": data.get("currency"),
            "stock_uom": data.get("stock_uom"),
            "base_amount": flt(data.get("base_amount"), float_precision),
            "base_rate": flt(data.get("base_rate"), float_precision),
            "request_for_quotation": data.get("request_for_quotation"),
            "valid_till": data.get("valid_till"),
            "expected_delivery_date": data.get("expected_delivery_date"),
            "lead_time_days": data.get("lead_time_days"),
            "score": "",
            "total_price": "",
        }

        row["price_per_unit"] = flt(row["price"]) / (flt(data.get("stock_qty")) or 1)

        # map for report view of form {'supplier1'/'item1':[{},{},...]}
        group_wise_map[group].append(row)

        # map for chart preparation of the form {'supplier1': {'qty': 'price'}}
        supplier = data.get("supplier_name")
        if filters.get("item_code"):
            if supplier not in supplier_qty_price_map:
                supplier_qty_price_map[supplier] = {}
            supplier_qty_price_map[supplier][row["qty"]] = row["price"]

        groups.append(group)
        suppliers.append(supplier)
        qty_list.append(data.get("qty"))

    groups = list(set(groups))
    suppliers = list(set(suppliers))
    qty_list = list(set(qty_list))

    highlight_min_price = group_by_field == "item_code" or filters.get("item_code")

    # final data format for report view
    for group in groups:
        # each group is either a supplier or an item
        group_entries = group_wise_map[group]  # all entries pertaining to item/supplier
        total_price = 0
        if filters.get("categorize_by") == "Categorize by Supplier" and filters.get(
            "request_for_quotation"
        ):
            for group_entry in group_entries:
                total_price += group_entry["price"]

        group_entries[0].update({"total_price": total_price})
        group_entries[0].update(
            {group_by_field: group}
        )  # Add item/supplier name in first group row

        if highlight_min_price:
            prices = [group_entry["price_per_unit"] for group_entry in group_entries]
            min_price = min(prices)

        for entry in group_entries:
            if highlight_min_price and entry["price_per_unit"] == min_price:
                entry["min"] = 1
            out.append(entry)

        report_name = "Item Price History by Supplier"
        base_url = "/app/query-report/" + quote(report_name)

        if filters.get("categorize_by") == "Categorize by Item":
            suppliers_for_item = [entry["supplier_name"] for entry in group_entries]
            # Store as JSON string (frontend will parse)
            group_entries[0]["supplier_select_options"] = frappe.as_json(suppliers_for_item)
            params = {"item_code": group_entries[0]['item_code'] if group_entries[0]['item_code'] else group, "limit": 5}
            query_string = urlencode(params)
            price_history_url = f"{frappe.utils.get_url()}{base_url}?{query_string}"
            group_entries[0]["price_history_link"] = f'<a href="{price_history_url}" target="_blank">View History</a>'
            group_entries[0]["price_history_link"] = f'<a href="#" class="view-history" data-item="{group}">View History</a>'


    if filters.get("categorize_by") == "Categorize by Supplier" and filters.get(
        "request_for_quotation"
    ):
        min_total_price = 0
        max_total_price = 0

        doc = frappe.get_doc(
            "Request for Quotation", filters.get("request_for_quotation")
        )

        base_date = doc.modified.date()
        fastest_delivery_date = None
        slowest_delivery_date = None
        for group in groups:
            if not min_total_price:
                min_total_price = group_wise_map[group][0]["total_price"]
            if not max_total_price:
                max_total_price = group_wise_map[group][0]["total_price"]
            if not fastest_delivery_date:
                fastest_delivery_date = group_wise_map[group][0][
                    "expected_delivery_date"
                ]
            if not slowest_delivery_date:
                slowest_delivery_date = group_wise_map[group][0][
                    "expected_delivery_date"
                ]

            min_total_price = min(
                min_total_price, max(0, group_wise_map[group][0]["total_price"])
            )
            max_total_price = max(
                max_total_price, max(0, group_wise_map[group][0]["total_price"])
            )
            

            fastest_delivery_date = min(
                fastest_delivery_date,
                max(
                    base_date, group_wise_map[group][0]["expected_delivery_date"]
                ),
            )
            
            slowest_delivery_date = max(
                slowest_delivery_date,
                max(
                    base_date, group_wise_map[group][0]["expected_delivery_date"]
                ),
            )


        for group in groups:

            score = get_supplier_score(
                group_wise_map[group][0]["total_price"],
                group_wise_map[group][0]["expected_delivery_date"],
                min_total_price,
                max_total_price,
                fastest_delivery_date,
                slowest_delivery_date,
                0.5,
                0.5,
            )

            group_wise_map[group][0]["score"] = score

    if filters.get("item_code"):
        # render chart only for one item comparison
        chart_data = supplier_quotation_comparison_module.prepare_chart_data(
            suppliers, qty_list, supplier_qty_price_map
        )

    return out, chart_data


def get_columns(filters):
    currency = frappe.get_cached_value(
        "Company", filters.get("company"), "default_currency"
    )

    group_by_columns = [
        {
            "fieldname": "supplier_name",
            "label": _("Supplier"),
            "fieldtype": "Link",
            "options": "Supplier",
            "width": 150,
        },
        {
            "fieldname": "item_code",
            "label": _("Item"),
            "fieldtype": "Link",
            "options": "Item",
            "width": 150,
        },
    ]

    columns = [
        {
            "fieldname": "uom",
            "label": _("UOM"),
            "fieldtype": "Link",
            "options": "UOM",
            "width": 90,
        },
        {"fieldname": "qty", "label": _("Quantity"), "fieldtype": "Float", "width": 80},
        {
            "fieldname": "stock_uom",
            "label": _("Stock UOM"),
            "fieldtype": "Link",
            "options": "UOM",
            "width": 90,
        },
        {
            "fieldname": "currency",
            "label": _("Currency"),
            "fieldtype": "Link",
            "options": "Currency",
            "width": 110,
        },
        {
            "fieldname": "price",
            "label": _("Price"),
            "fieldtype": "Currency",
            "options": "currency",
            "width": 110,
        },
        {
            "fieldname": "price_per_unit",
            "label": _("Price per Unit (Stock UOM)"),
            "fieldtype": "Currency",
            "options": "currency",
            "width": 120,
        },
        {
            "fieldname": "base_amount",
            "label": _("Price ({0})").format(currency),
            "fieldtype": "Currency",
            "options": "price_list_currency",
            "width": 180,
        },
        {
            "fieldname": "base_rate",
            "label": _("Price Per Unit ({0})").format(currency),
            "fieldtype": "Currency",
            "options": "price_list_currency",
            "width": 180,
        },
        {
            "fieldname": "quotation",
            "label": _("Supplier Quotation"),
            "fieldtype": "Link",
            "options": "Supplier Quotation",
            "width": 200,
        },
        {
            "fieldname": "valid_till",
            "label": _("Valid Till"),
            "fieldtype": "Date",
            "width": 100,
        },
        {
            "fieldname": "expected_delivery_date",
            "label": _("Expected Delivery Date"),
            "fieldtype": "Date",
            "width": 120,
        },
        {
            "fieldname": "lead_time_days",
            "label": _("Lead Time (Days)"),
            "fieldtype": "Int",
            "width": 100,
        },
        {
            "fieldname": "request_for_quotation",
            "label": _("Request for Quotation"),
            "fieldtype": "Link",
            "options": "Request for Quotation",
            "width": 150,
        },
        {
            # Data type in not defined here as we don't want any value if not assigned
            "fieldname": "score",
            "label": _("Score") + " (higher is better)",
            "width": 176,
        },
        {
            # Data type in not defined here as we don't want any value if not assigned
            "fieldname": "total_price",
            "label": _("Total Price"),
            "width": 150,
        },
        {
            "fieldname": "supplier_select",
            "label": _("Select Supplier"),
            "fieldtype": "HTML",
            "width": 180,
        },
        {
            "fieldname": "price_history_link",
            "label": _("Price History"),
            "fieldtype": "HTML",
            "width": 150,
        },
    ]

    if filters.get("categorize_by") == "Categorize by Item":
        group_by_columns.reverse()

    columns[0:0] = group_by_columns  # add positioned group by columns to the report
    if filters.get("categorize_by") != "Categorize by Item":
    # Remove the supplier_select column when not categorizing by Item
        columns = [col for col in columns if col["fieldname"] != "supplier_select"]
    return columns


supplier_quotation_comparison_module.get_data = get_data
supplier_quotation_comparison_module.prepare_data = prepare_data
supplier_quotation_comparison_module.get_columns = get_columns


def get_supplier_score(
    price: float,
    delivery_date: date,
    min_price: float,
    max_price: float,
    fastest_delivery_date: date,
    slowest_delivery_date: date,
    price_weight: float = 0.7,
    delivery_weight: float = 0.3,
) -> float:
    """
    Returns a combined score based on quoted price and delivery date.

    Score is normalized to a scale of 0 to 1 where:
    - lower price is better
    - earlier delivery is better

    Weights can be adjusted to prioritize one factor over the other.
    """

    # Avoid division by zero
    price_range = max_price - min_price or 1
    delivery_range = (slowest_delivery_date - fastest_delivery_date).days or 1

    # Normalize scores
    price_score = (max_price - price) / price_range
    delivery_score = (slowest_delivery_date - delivery_date).days / delivery_range

    # Weighted final score
    final_score = (price_score * price_weight) + (delivery_score * delivery_weight)
    return round(final_score, 2)
