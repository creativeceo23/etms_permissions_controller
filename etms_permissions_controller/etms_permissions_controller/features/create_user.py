import frappe
import json
from frappe.utils.password import encrypt

@frappe.whitelist()
def create_user_from_access_request(docname):
    try:
        access_request = frappe.get_doc("User Access Request", docname)

        # === 1. Validate Required Fields ===
        required_fields = ["nu_email", "nu_first_name"]
        for field in required_fields:
            if not access_request.get(field):
                frappe.throw(f"{field.replace('_', ' ').title()} is required")

        # === 2. Determine if password is needed ===
        send_email = 1 if access_request.nu_send_welcome_email else 0
        password = None

        if not send_email:
            password = access_request.get_password("user_password")
            if not password:
                frappe.throw("Password is required when welcome email is disabled")

        # === 3. Create User ===
        user = frappe.new_doc("User")
        user.update({
            "email": access_request.nu_email,
            "first_name": access_request.nu_first_name,
            "middle_name": access_request.nu_middle_name or "",
            "last_name": access_request.nu_last_name or "",
            "language": access_request.nu_language,
            "time_zone": access_request.nu_time_zone,
            "send_welcome_email": send_email,
            "user_type": "System User",
            "enabled": 1
        })

        if password:
            user.new_password = password

        # === 4. Assign Role Profile or Roles ===
        if access_request.role_profile_name:
            user.role_profile_name = access_request.role_profile_name
        else:
            if not access_request.roles:
                frappe.throw("At least one role is required if no Role Profile is selected")
            for role_entry in access_request.roles:
                if frappe.db.exists("Role", role_entry.role):
                    user.append("roles", {"role": role_entry.role})

        # === 5. Assign Module Profile or Block Modules ===
        if access_request.module_profile:
            user.module_profile = access_request.module_profile
        else:
            for block in access_request.block_modules:
                user.append("block_modules", {"module": block.module})

        user.insert(ignore_permissions=True)
        user.add_comment("Comment", f"User Created via access request {docname}")

        # === 6. Update Access Request ===
        update_data = {"status": "Applied"}
        if password:
            update_data["user_password"] = encrypt(password)
        frappe.db.set_value("User Access Request", docname, update_data)

        frappe.db.commit()

        return {
            "success": True,
            "message": f"User {access_request.nu_email} created successfully",
            "user": access_request.nu_email,
            "password": password if password else None
        }

    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), f"User creation failed for {docname}")
        frappe.throw(f"Error creating user: {str(e)}")
