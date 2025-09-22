columns = [
    {
        "label": "Invoice Date",
        "fieldname": "invoice_date",
        "fieldtype": "Date",
        "width": 125,
    },
    {
        "label": "Purchase Invoice",
        "fieldname": "invoice",
        "fieldtype": "Link",
        "options": "Purchase Invoice",
        "width": 175,
    },
    {
        "label": "Item Code",
        "fieldname": "item_code",
        "fieldtype": "Link",
        "options": "Item",
        "width": 225,
    },
    {
        "label": "Supplier",
        "fieldname": "supplier",
        "fieldtype": "Link",
        "options": "Supplier",
        "width": 175,
    },
    {"label": "Rate", "fieldname": "rate", "fieldtype": "Currency", "width": 100},
    {"label": "Qty", "fieldname": "qty", "fieldtype": "Float", "width": 100},
    {"label": "Amount", "fieldname": "amount", "fieldtype": "Currency", "width": 120},
    {
        "label": "Supplier Invoice",
        "fieldname": "supplier_invoice",
        "fieldtype": "Data",
        "width": 135,
    },
    {
        "label": "Supplier Invoice Number",
        "fieldname": "supplier_invoice_number",
        "fieldtype": "Int",
        "width": 200,
    },
    {
        "label": "Supplier Invoice Date",
        "fieldname": "supplier_invoice_date",
        "fieldtype": "Date",
        "width": 200,
    },
]


data = [
    {
        "invoice_date": datetime.date(2025, 8, 28),
        "invoice": "PINV-25-00001",
        "item_code": "Round Bar Fiber 35.00 mm",
        "supplier": "ABC Supplier",
        "rate": 20.0,
        "qty": 9.0,
        "amount": 180.0,
        "supplier_invoice": None,
        "supplier_invoice_number": 4564,
        "supplier_invoice_date": datetime.date(2025, 8, 28),
    }
]
