app_name = "etms_permissions_controller"
app_title = "Etms Permissions Controller"
app_publisher = "Ebkar"
app_description = "This app for frappe Perms controller"
app_email = "mostafaallam411@gmail.com"
app_license = "mit"


fixtures = [
    {
        "dt": "Custom Field",
        "filters": [
            ["name", "in", ["User Permission-custom_by_user_access_request" ,
                           "User Permission-custom_created_via_user_access_request",
                            "User Permission-custom_column_break_xfcyx",
                            "User Permission-custom_updated_by_user_access_request"]]
        ]
    }
]

app_include_js = ["custom_js/user_access_request.min.js"]

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "etms_permissions_controller",
# 		"logo": "/assets/etms_permissions_controller/logo.png",
# 		"title": "Etms Permissions Controller",
# 		"route": "/etms_permissions_controller",
# 		"has_permission": "etms_permissions_controller.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/etms_permissions_controller/css/etms_permissions_controller.css"
# app_include_js = "/assets/etms_permissions_controller/js/etms_permissions_controller.js"

# include js, css files in header of web template
# web_include_css = "/assets/etms_permissions_controller/css/etms_permissions_controller.css"
# web_include_js = "/assets/etms_permissions_controller/js/etms_permissions_controller.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "etms_permissions_controller/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
doctype_js = {"User Permission" : "public/js/user_permission.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "etms_permissions_controller/public/icons.svg"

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
# 	"methods": "etms_permissions_controller.utils.jinja_methods",
# 	"filters": "etms_permissions_controller.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "etms_permissions_controller.install.before_install"
# after_install = "etms_permissions_controller.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "etms_permissions_controller.uninstall.before_uninstall"
# after_uninstall = "etms_permissions_controller.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "etms_permissions_controller.utils.before_app_install"
# after_app_install = "etms_permissions_controller.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "etms_permissions_controller.utils.before_app_uninstall"
# after_app_uninstall = "etms_permissions_controller.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "etms_permissions_controller.notifications.get_notification_config"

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
    "User Permission": {
        "on_trash": "etms_permissions_controller.etms_permissions_controller.api.on_trash.on_trash"
    }
}
# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"etms_permissions_controller.tasks.all"
# 	],
# 	"daily": [
# 		"etms_permissions_controller.tasks.daily"
# 	],
# 	"hourly": [
# 		"etms_permissions_controller.tasks.hourly"
# 	],
# 	"weekly": [
# 		"etms_permissions_controller.tasks.weekly"
# 	],
# 	"monthly": [
# 		"etms_permissions_controller.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "etms_permissions_controller.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "etms_permissions_controller.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "etms_permissions_controller.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["etms_permissions_controller.utils.before_request"]
# after_request = ["etms_permissions_controller.utils.after_request"]

# Job Events
# ----------
# before_job = ["etms_permissions_controller.utils.before_job"]
# after_job = ["etms_permissions_controller.utils.after_job"]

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
# 	"etms_permissions_controller.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

