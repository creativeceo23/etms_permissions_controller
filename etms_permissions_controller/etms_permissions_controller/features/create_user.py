import frappe
import json
from frappe.utils.password import encrypt

@frappe.whitelist()
def create_user_from_access_request(docname):
    """Create user and then assign roles, storing password securely"""
    try:
        doc = frappe.get_doc("User Access Request", docname)
        
        # Validate required fields
        if not doc.nu_email:
            frappe.throw("Email address is required")
        if not doc.nu_first_name:
            frappe.throw("First name is required")

        # Generate secure password
        password = frappe.generate_hash(length=12)
        
        # 1. First create the basic user
        user = frappe.new_doc("User")
        user.update({
            "email": doc.nu_email,
            "first_name": doc.nu_first_name,
            "middle_name": doc.nu_middle_name or "",
            "last_name": doc.nu_last_name or "",
            "language": doc.nu_language,
            "time_zone": doc.nu_time_zone,
            "send_welcome_email": 1 if doc.nu_send_welcome_email else 0,
            "user_type": "System User",
            "enabled": 1,
            "new_password": password  # Sets initial password
        })
        user.insert(ignore_permissions=True)
        
        # 2. Then assign roles (if not using role profile)
        if not doc.role_profile_name:
            roles = json.loads(doc.roles_data) if doc.roles_data else []
            for role in roles:
                if frappe.db.exists("Role", role):
                    user.append("roles", {"role": role})
            user.save()
        
        # 3. Store encrypted password in the request doc
        frappe.db.set_value("User Access Request", docname, {
            "user_password": encrypt(password),
            "status": "Applied"
        })
        
        frappe.db.commit()

        user.add_comment("Comment", f"User Created via access request {docname}")


        # Return success response
        return {
            "success": True,
            "message": f"User {doc.nu_email} created successfully",
            "user": doc.nu_email,
            "password": password  # Only returned for immediate use
        }

    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(f"User creation failed for {docname}")
        frappe.throw(f"Error creating user: {str(e)}")