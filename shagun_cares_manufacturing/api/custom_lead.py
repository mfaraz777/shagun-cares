import frappe
from frappe.utils import now_datetime, add_to_date, get_datetime


def validate(doc, method):
    roles = frappe.get_roles(frappe.session.user)

    if "System Manager" in roles or "Shagun Cares Admin" in roles:
        return
    created_time = get_datetime(doc.creation)
    one_hour_later = add_to_date(created_time, hours=1)

    if now_datetime() > one_hour_later:
        frappe.throw("You cannot edit this record after 1 hour of creation.")
