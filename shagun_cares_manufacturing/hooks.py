app_name = "shagun_cares_manufacturing"
app_title = "Shagun Cares Manufacturing"
app_publisher = "Avi Root Info Solutions"
app_description = "An application for managing the production of goods"
app_email = "mujahid.siddiqui@rootinfosol.com"
app_license = "mit"

# Apps
# ------------------
import shagun_cares_manufacturing.overrides.quality_inspection_override
import shagun_cares_manufacturing.overrides.quotation_compaision_report_override
import shagun_cares_manufacturing.overrides.custom_request_for_quotation
import shagun_cares_manufacturing.overrides.custom_make_po_from_supplier_quotation
import shagun_cares_manufacturing.overrides.custom_purchase_order

# required_apps = []

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
    {
        "name": "shagun_cares_manufacturing",
        "logo": "/assets/shagun_cares_manufacturing/logo.png",
        "title": "Shagun Cares Manufacturing",
        "route": "/shagun_cares_manufacturing",
        # "has_permission": "shagun_cares_manufacturing.api.permission.has_app_permission"
    }
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/shagun_cares_manufacturing/css/shagun_cares_manufacturing.css"
app_include_js = [
    "/assets/shagun_cares_manufacturing/js/supplier_quotation_comparison.js",
    "/assets/shagun_cares_manufacturing/js/module_editor.js",
]

# include js, css files in header of web template
# web_include_css = "/assets/shagun_cares_manufacturing/css/shagun_cares_manufacturing.css"
# web_include_js = "/assets/shagun_cares_manufacturing/js/shagun_cares_manufacturing.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "shagun_cares_manufacturing/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_js = {
    "Quality Inspection Template": "public/js/quality_inspection_template.js",
    "Quality Inspection": "public/js/quality_inspection.js",
    "Item": "public/js/item.js",
    "Purchase Receipt": "public/js/purchase_receipt.js",
    "Material Request": "public/js/material_request.js",
    "Request for Quotation": "public/js/request_for_quotation.js",
    "User": "public/js/user.js",
    "Lead": "public/js/lead.js",
    "Purchase Invoice" : "public/js/purchase_invoice.js"
}

override_doctype_class = {
    "Quality Inspection": "shagun_cares_manufacturing.api.custom_quality_inspection.CustomQualityInspection",
    "Batch": "shagun_cares_manufacturing.api.custom_batch.CustomBatch",
    "Purchase Receipt": "shagun_cares_manufacturing.api.custom_purchase_receipt.CustomPurchaseReceipt",
    "Request for Quotation": "shagun_cares_manufacturing.api.custom_request_for_quotation.CustomRequestforQuotation",
    "Supplier Quotation": "shagun_cares_manufacturing.api.custom_supplier_quotation.CustomSupplierQuotation",
}

# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "shagun_cares_manufacturing/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "shagun_cares_manufacturing.utils.jinja_methods",
# 	"filters": "shagun_cares_manufacturing.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "shagun_cares_manufacturing.install.before_install"
# after_install = "shagun_cares_manufacturing.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "shagun_cares_manufacturing.uninstall.before_uninstall"
# after_uninstall = "shagun_cares_manufacturing.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "shagun_cares_manufacturing.utils.before_app_install"
# after_app_install = "shagun_cares_manufacturing.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "shagun_cares_manufacturing.utils.before_app_uninstall"
# after_app_uninstall = "shagun_cares_manufacturing.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "shagun_cares_manufacturing.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

fixtures = [
    {
        "dt": "Workflow",
        "filters": [["name", "in", ["Supplier Quotation Price Approval"]]],
    },
    {"dt": "Workflow State"},
    {"dt": "Workflow Action Master"},
]

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

doc_events = {
    "Quality Inspection": {
        "before_save": "shagun_cares_manufacturing.api.custom_quality_inspection.validate_inspection_status",
    },
    "Supplier Quotation": {
        "before_submit": "shagun_cares_manufacturing.api.supplier_quotation_custom.check_price_increase",
        "on_submit": "shagun_cares_manufacturing.api.supplier_quotation_custom.send_mail_on_submit",
        "validate": "shagun_cares_manufacturing.api.supplier_quotation_custom.send_mail_on_quotation_save",
    },
    "Purchase Order": {
        "on_submit": "shagun_cares_manufacturing.api.custom_purchase_order.send_mail_on_submit"
    },
    "Purchase Receipt": {
        "on_submit": "shagun_cares_manufacturing.api.custom_purchase_receipt.update_goods_in_transit_and_send_mail",
        # "after_submit": "shagun_cares_manufacturing.api.custom_purchase_receipt.custom_make_stock_entry_hook"
    },
    "Lead": {
        "validate": "shagun_cares_manufacturing.api.custom_lead.validate",
    },
    "User": {
        "before_insert": "shagun_cares_manufacturing.api.custom_user.remove_modules",
    },
    "Purchase Invoice": {
        "on_submit" : "shagun_cares_manufacturing.api.custom_purchase_invoice.create_debit_note_from_purchase_invoice"
    }
    # "Stock Entry":{
    #     "on_submit" : "shagun_cares_manufacturing.api.custom_stock_entry.move_rejected_stocks"
    # }
}


# app_include_templates = {
#     "templates/pages/rfq.html": "shagun_cares_manufacturing/templates/includes/rfq/rfq.html"
# }


# doc_events = {
#     "Material Request": {
#         "on_submit": "shagun_cares_manufacturing.public.py.material_request_submit.create_rfq_on_submit"
#     }
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"shagun_cares_manufacturing.tasks.all"
# 	],
# 	"daily": [
# 		"shagun_cares_manufacturing.tasks.daily"
# 	],
# 	"hourly": [
# 		"shagun_cares_manufacturing.tasks.hourly"
# 	],
# 	"weekly": [
# 		"shagun_cares_manufacturing.tasks.weekly"
# 	],
# 	"monthly": [
# 		"shagun_cares_manufacturing.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "shagun_cares_manufacturing.install.before_tests"

# Overriding Methods
# ------------------------------
#
override_whitelisted_methods = {
    "erpnext.buying.doctype.request_for_quotation.request_for_quotation.create_supplier_quotation": "shagun_cares_manufacturing.api.supplier_quotation_custom.create_supplier_quotation",
    "erpnext.stock.doctype.purchase_receipt.purchase_receipt.make_stock_entry": "shagun_cares_manufacturing.api.custom_purchase_receipt.custom_make_stock_entry",
}
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "shagun_cares_manufacturing.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["shagun_cares_manufacturing.utils.before_request"]
# after_request = ["shagun_cares_manufacturing.utils.after_request"]

# Job Events
# ----------
# before_job = ["shagun_cares_manufacturing.utils.before_job"]
# after_job = ["shagun_cares_manufacturing.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"shagun_cares_manufacturing.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }
