import frappe

@frappe.whitelist()
def edit_user_role_and_module(docname):
    """
    Apply role and module changes to a user based on a User Access Request.
    """
    try:
        # Fetch the User Access Request doc
        doc = frappe.get_doc("User Access Request", docname)
        user = frappe.get_doc("User", doc.target_user)

        # ===== Apply Role Profile if it exists =====
        if doc.role_profile_name:
            user.role_profile_name = doc.role_profile_name
            user.roles = []  # Clear existing manual roles
        else:
            # No role profile, apply roles from child table
            user.role_profile_name = None
            user.roles = []
            for row in doc.roles:
                user.append("roles", {
                    "role": row.role  # assumes child table has 'role' field
                })

        # ===== Apply Module Profile if it exists =====
        if doc.module_profile:
            user.module_profile = doc.module_profile
        else:
            # No module profile, use block_modules to generate one
            if doc.block_modules:
                profile_name = f"Custom Profile for {doc.target_user}"
                blocked = [row.module for row in doc.block_modules]  # صححت الاسم هنا

                all_modules = [m.name for m in frappe.get_all("Module Def")]
                allowed_modules = [m for m in all_modules if m not in blocked]

                # Create or update the module profile
                if frappe.db.exists("Module Profile", profile_name):
                    profile = frappe.get_doc("Module Profile", profile_name)
                    profile.modules = [{"module": m} for m in allowed_modules]
                    profile.save()
                else:
                    profile = frappe.get_doc({
                        "doctype": "Module Profile",
                        "profile_name": profile_name,  # تأكد من هذا الحقل صحيح حسب DocType
                        "modules": [{"module": m} for m in allowed_modules]
                    })
                    profile.insert(ignore_permissions=True)

                user.module_profile = profile_name
            else:
                user.module_profile = None

        # Save the user
        user.save(ignore_permissions=True)

        frappe.db.set_value("User Access Request", docname, "status", "Applied")
        frappe.db.commit()

        return {
            "status": "success",
            "message": f"User {doc.target_user} roles and modules updated successfully."
        }

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "edit_user_role_and_module")
        return {
            "status": "error",
            "message": str(e)
        }
