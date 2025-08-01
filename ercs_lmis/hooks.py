app_name = "ercs_lmis"
app_title = "Ethiopian Red Cross Society Land Management Information System"
app_publisher = "Rackmint System PLC"
app_description = "Ethiopian Red Cross Society Land Management Information System"
app_email = "info@rackmintsys.com"
app_license = "MIT"

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/ercs_lmis/css/ercs_lmis.css"
# app_include_js = "/assets/ercs_lmis/js/ercs_lmis.js"


# Include global JavaScript files in the Frappe Desk
app_include_js = [
    "/assets/ercs_lmis/js/user_context_display.js",
    "/assets/ercs_lmis/js/hide_name_column.js",
    "public/js/region_workspace.js"
    # "/assets/ercs_lmis/js/region_dashboard.js",
    # "public/js/hide_name_column.js",
    # "/assets/ercs_lmis/js/payment.js",
    # "/assets/ercs_lmis/js/lease_agreement.js",
    # "Lease Agreement": "/assets/ercs_lmis/js/lease_agreement.js"
    # Add other JS files here if you have them, e.g., your_other_script.js
]
app_include_css = ["public/css/region_workspace.css"]

# include js, css files in header of web template
# web_include_css = "/assets/ercs_lmis/css/ercs_lmis.css"
# web_include_js = "/assets/ercs_lmis/js/ercs_lmis.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "ercs_lmis/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}
page_js = {
    "region-dashboard": "public/js/region_dashboard.js",
    # "region-drilldown": "public/js/region_drilldown_dashboard.js"
}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_js = {
    "Payment": "public/js/payment.js"
}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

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

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "ercs_lmis.utils.jinja_methods",
# 	"filters": "ercs_lmis.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "ercs_lmis.install.before_install"
# after_install = "ercs_lmis.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "ercs_lmis.uninstall.before_uninstall"
# after_uninstall = "ercs_lmis.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "ercs_lmis.utils.before_app_install"
# after_app_install = "ercs_lmis.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "ercs_lmis.utils.before_app_uninstall"
# after_app_uninstall = "ercs_lmis.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "ercs_lmis.notifications.get_notification_config"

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

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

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
    "Lease Agreement": {
        "before_insert": [
            "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.doctype.lease_agreement.lease_agreement.generate_lease_agreement_number"
        ],
        "after_insert": [
            "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.doctype.lease_agreement.lease_agreement.generate_billing_schedule"
        ]
    },

    "Rooms": {
        "before_save": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.rooms.generate_room_code",
        "after_insert": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.rooms.increment_room_count",
        "on_trash": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.rooms.decrement_room_count"
    },
    "Invoice": {
        "before_insert": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.custom_naming_series.set_invoice_name",        
    },
    
}


permission_query_conditions = {
    "Properties": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.properties_permission_query_conditions",
    "Rooms": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.rooms_permission_query_conditions",
    "Tenants": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.tenant_permission_query_conditions",
    "Lease Agreement": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.lease_agreement_permission_query_conditions",
    "Payment": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.payment_entry_permission_query_conditions",
    "Invoice": "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query.sales_invoice_permission_query_conditions",
    # repeat for others
}


# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"ercs_lmis.tasks.all"
# 	],
# 	"daily": [
# 		"ercs_lmis.tasks.daily"
# 	],
# 	"hourly": [
# 		"ercs_lmis.tasks.hourly"
# 	],
# 	"weekly": [
# 		"ercs_lmis.tasks.weekly"
# 	],
# 	"monthly": [
# 		"ercs_lmis.tasks.monthly"
# 	],
# }
scheduler_events = {
    "daily": [
        "ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.utills.update_overdue_bills"
    ]
}


# Testing
# -------

# before_tests = "ercs_lmis.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "ercs_lmis.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "ercs_lmis.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["ercs_lmis.utils.before_request"]
# after_request = ["ercs_lmis.utils.after_request"]

# Job Events
# ----------
# before_job = ["ercs_lmis.utils.before_job"]
# after_job = ["ercs_lmis.utils.after_job"]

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
# 	"ercs_lmis.auth.validate"
# ]

