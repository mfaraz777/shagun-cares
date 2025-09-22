import erpnext.stock.doctype.batch.batch as batch_module
from frappe.utils.jinja import render_template
from frappe.model.naming import make_autoname
import re
import frappe
from datetime import datetime

class CustomBatch(batch_module.Batch):

    def get_name_from_naming_series(self):
        naming_series_prefix = frappe.db.get_single_value("Stock Settings", "naming_series_prefix")
        if self.reference_doctype == "Purchase Receipt":
            purchase_receipt_doc = frappe.get_doc("Purchase Receipt", self.reference_name)
            if not naming_series_prefix:
                naming_series_prefix = "BATCH-"
            invoice_number = purchase_receipt_doc.custom_supplier_invoice_number
            supplier_code = purchase_receipt_doc.custom_supplier_code
            invoice_date = purchase_receipt_doc.custom_supplier_invoice_date
            naming_series_prefix = replace_placeholders(naming_series_prefix, supplier_code, invoice_number, invoice_date)
            naming_series_prefix = naming_series_prefix + ".#####"
            name = strip_trailing_number_leading_zeros(make_autoname(naming_series_prefix))
            return name
        else:
            naming_series_prefix = batch_module._get_batch_prefix()
		# validate_template(naming_series_prefix)
            naming_series_prefix = render_template(str(naming_series_prefix), self.__dict__)
            key = batch_module._make_naming_series_key(naming_series_prefix)
            name = make_autoname(key)
            return name
        

def strip_trailing_number_leading_zeros(s):
    match = re.search(r'^(.*[+\-/_\\])(\d+)$', s)
    if match:
        prefix, number = match.groups()
        return prefix + str(int(number))
    return s

def replace_placeholders(template, supplier_code, invoice_number, invoice_date):

    replacements = {
        r'SC': supplier_code,
        r'IN': str(invoice_number),
        r'(dd|DD)': invoice_date.strftime('%d'),
        r'(mm|MM)': invoice_date.strftime('%m'),
        r'(yy|YY)': invoice_date.strftime('%y'),
        r'(yyyy|YYYY)': invoice_date.strftime('%Y'),
        r'(mmyy|MMYY|MMyy|mmYY)': invoice_date.strftime('%m%y'),
    }

    for pattern, value in replacements.items():
        template = re.sub(pattern, value, template)

    return template
