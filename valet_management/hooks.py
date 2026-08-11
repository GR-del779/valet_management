app_name = "valet_management"
app_title = "Valet Management"
app_publisher = "Rajesh"
app_description = "WhatsApp-based Valet Parking Management"
app_email = "rajeshgadapa25@gmail.com"
app_license = "mit"

# Apps
# ------------------

# frappe_whatsapp and frappe_whatsapp_chatbot are both required:
#   frappe_whatsapp  — WhatsApp Message doctype & outbound sending
#   frappe_whatsapp_chatbot — routes inbound messages; calls our keyword scripts
required_apps = ["frappe_whatsapp", "frappe_whatsapp_chatbot"]

fixtures = [
	{
		"dt": "Custom Field",
		"filters": [
			[
				"name",
				"in",
				[
					"Lead-valet_visit_count",
					"Lead-first_valet_visit",
					"Lead-last_valet_visit",
					"Parking Ticket-crm_lead",
				],
			]
		],
	}
]

# Fixtures — exported to valet_management/fixtures/ and imported on bench migrate
# NOTE: WhatsApp Keyword Reply uses autoname format:{title}-{#####} so it cannot
# be imported via fixtures. The two valet keyword replies ("Valet PARK" and
# "Valet Get My Car") were seeded directly via bench console.
# See: valet_management/fixtures/whatsapp_keyword_reply.json for reference.

doc_events = {
	"Parking Ticket": {
		"after_insert": "valet_management.valet_management.crm_integration.on_parking_ticket_crm_sync",
		"on_update": [
			"valet_management.valet_management.whatsapp.outbound.on_ticket_update",
			"valet_management.valet_management.crm_integration.on_parking_ticket_crm_sync",
		],
	},
	"Key Tag": {
		"validate": "valet_management.valet_management.doctype.key_tag.key_tag.validate_customer_key_tag_uniqueness",
	},
	# WhatsApp Message inbound is handled by frappe_whatsapp_chatbot flows.
}

# exempt_from_csrf_checks was needed when the PWA sent no CSRF token.
# Removed after migrating to the frappe-ui vite plugin (jinjaBootData +
# context.boot in valet.py), which injects window.csrf_token via the
# standard boot dict so frappeRequest sends X-Frappe-CSRF-Token on every call.
# Verified: all four endpoints (get_dashboard_counts, get_tickets, get_ticket,
# update_ticket_status) return 200 with the token present. — 2026-08-10

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "valet_management",
# 		"logo": "/assets/valet_management/logo.png",
# 		"title": "Valet Parking",
# 		"route": "/valet_management",
# 		"has_permission": "valet_management.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/valet_management/css/valet_management.css"
# app_include_js = "/assets/valet_management/js/valet_management.js"

# include js, css files in header of web template
# web_include_css = "/assets/valet_management/css/valet_management.css"
# web_include_js = "/assets/valet_management/js/valet_management.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "valet_management/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
doctype_list_js = {
	"Key Tag": "public/js/key_tag_list.js"
}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "valet_management/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

website_route_rules = [
	{"from_route": "/valet/<path:app_path>", "to_route": "valet"},
]

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "valet_management.utils.jinja_methods",
# 	"filters": "valet_management.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "valet_management.install.before_install"
# after_install = "valet_management.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "valet_management.uninstall.before_uninstall"
# after_uninstall = "valet_management.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "valet_management.utils.before_app_install"
# after_app_install = "valet_management.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "valet_management.utils.before_app_uninstall"
# after_app_uninstall = "valet_management.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "valet_management.notifications.get_notification_config"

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
# (Business logic doc_events live in valet_management/valet_management/hooks.py)

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"valet_management.tasks.all"
# 	],
# 	"daily": [
# 		"valet_management.tasks.daily"
# 	],
# 	"hourly": [
# 		"valet_management.tasks.hourly"
# 	],
# 	"weekly": [
# 		"valet_management.tasks.weekly"
# 	],
# 	"monthly": [
# 		"valet_management.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "valet_management.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "valet_management.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "valet_management.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["valet_management.utils.before_request"]
# after_request = ["valet_management.utils.after_request"]

# Job Events
# ----------
# before_job = ["valet_management.utils.before_job"]
# after_job = ["valet_management.utils.after_job"]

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
# 	"valet_management.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []