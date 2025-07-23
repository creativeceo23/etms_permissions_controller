# Copyright (c) 2025, Ebkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class UserAccessRequest(Document):
    pass

@frappe.whitelist()
def get_user_roles(user):
    """Get roles for a user, bypassing permission checks"""
    if not frappe.has_permission("User", "read", user):
        frappe.throw("Not permitted", frappe.PermissionError)
    
    roles = frappe.db.sql_list("""
        SELECT role FROM `tabHas Role`
        WHERE parent = %s AND parenttype = 'User'
    """, user)
    
    return roles

@frappe.whitelist()
def get_user_modules(user):
    """Get blocked modules for a user, bypassing permission checks"""
    if not frappe.has_permission("User", "read", user):
        frappe.throw("Not permitted", frappe.PermissionError)
    
    modules = frappe.db.sql_list("""
        SELECT module FROM `tabBlock Module`
        WHERE parent = %s AND parenttype = 'User'
    """, user)
    
    return modules

@frappe.whitelist()
def get_user_permissions(user):
    """Get all user permissions for a user with complete field mapping"""
    if not frappe.has_permission("User", "read", user):
        frappe.throw("Not permitted", frappe.PermissionError)
    
    # Get all fields from User Permission doctype
    perm_fields = frappe.get_meta("User Permission").get_fieldnames_with_value()
    
    # Get all permissions for the user
    permissions = frappe.get_all("User Permission",
        filters={"user": user},
        fields=perm_fields
    )
    
    # Map standard fields to custom table fields
    mapped_permissions = []
    for perm in permissions:
        mapped_perm = {
            "user": perm.get("user"),
            "allow_doc": perm.get("allow"),  # Standard field is 'allow'
            "for_value": perm.get("for_value"),
            "is_default": perm.get("is_default", 0),
            "hide_descendants": perm.get("hide_descendants", 0),
            "apply_to_all_doctypes": perm.get("apply_to_all_doctypes", 0),
            "applicable_for": perm.get("applicable_for")
        }
        mapped_permissions.append(mapped_perm)
    
    return mapped_permissions