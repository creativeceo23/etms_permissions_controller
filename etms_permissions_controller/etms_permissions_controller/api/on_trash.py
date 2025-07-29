import frappe
from frappe import _

def on_trash(doc, method):
    if doc.custom_created_via_user_access_request or doc.custom_updated_by_user_access_request:
        frappe.throw(_("This record was created or updated via a User Access Request and cannot be deleted."))
