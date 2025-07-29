# Copyright (c) 2025, Ebkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document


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
    if not frappe.has_permission("User", "read", user):
        frappe.throw("Not permitted", frappe.PermissionError)

    perm_fields = [
        "name",                   # <-- مهم جداً تضمينه هنا
        "user",
        "allow",
        "for_value",
        "is_default",
        "hide_descendants",
        "apply_to_all_doctypes",
        "applicable_for"
    ]

    permissions = frappe.get_all(
        "User Permission",
        filters={"user": user},
        fields=perm_fields
    )

    mapped_permissions = []
    for perm in permissions:
        mapped_perm = {
            "doctype": "User Permission",
            "docname": perm.get("name"),   # اسم السجل
            "user": perm.get("user"),
            "allow_doc": perm.get("allow"),
            "for_value": perm.get("for_value"),
            "is_default": perm.get("is_default", 0),
            "hide_descendants": perm.get("hide_descendants", 0),
            "apply_to_all_doctypes": perm.get("apply_to_all_doctypes", 0),
            "applicable_for": perm.get("applicable_for")
        }
        mapped_permissions.append(mapped_perm)

    return mapped_permissions
