# import frappe

# @frappe.whitelist()
# def edit_user_role_and_module(docname):
#     """
#     Apply role and module changes to a user based on a User Access Request.
#     """
#     try:
#         # Fetch the User Access Request doc
#         doc = frappe.get_doc("User Access Request", docname)
#         user = frappe.get_doc("User", doc.target_user)

#         # ===== Apply Role Profile if it exists =====
#         if doc.role_profile_name:
#             user.role_profile_name = doc.role_profile_name
#             user.roles = []  # Clear existing manual roles
#         else:
#             # No role profile, apply roles from child table
#             user.role_profile_name = None
#             user.roles = []
#             for row in doc.roles:
#                 user.append("roles", {
#                     "role": row.role  # assumes child table has 'role' field
#                 })

#         # ===== Apply Module Profile if it exists =====
#         if doc.module_profile:
#             user.module_profile = doc.module_profile
#         else:
#             # No module profile, use block_modules to generate one
#             if doc.block_modules:
#                 profile_name = f"Custom Profile for {doc.target_user}"
#                 blocked = [row.module for row in doc.block_modules]  # صححت الاسم هنا

#                 all_modules = [m.name for m in frappe.get_all("Module Def")]
#                 allowed_modules = [m for m in all_modules if m not in blocked]

#                 # Create or update the module profile
#                 if frappe.db.exists("Module Profile", profile_name):
#                     profile = frappe.get_doc("Module Profile", profile_name)
#                     profile.modules = [{"module": m} for m in allowed_modules]
#                     profile.save()
#                 else:
#                     profile = frappe.get_doc({
#                         "doctype": "Module Profile",
#                         "profile_name": profile_name,  # تأكد من هذا الحقل صحيح حسب DocType
#                         "modules": [{"module": m} for m in allowed_modules]
#                     })
#                     profile.insert(ignore_permissions=True)

#                 user.module_profile = profile_name
#             else:
#                 user.module_profile = None

#         # Save the user
#         user.save(ignore_permissions=True)

#         frappe.db.set_value("User Access Request", docname, "status", "Applied")
#         frappe.db.commit()

#         return {
#             "status": "success",
#             "message": f"User {doc.target_user} roles and modules updated successfully."
#         }

#     except Exception as e:
#         frappe.log_error(frappe.get_traceback(), "edit_user_role_and_module")
#         return {
#             "status": "error",
#             "message": str(e)
#         }


import frappe

@frappe.whitelist()
def edit_user_role_and_module(docname):
    """
    Apply role, module, and permission changes to a user based on a User Access Request,
    including syncing the user_permission_table to User Permission.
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
                    "role": row.role
                })

        # ===== Apply Module Profile if it exists =====
        if doc.module_profile:
            user.module_profile = doc.module_profile
        else:
            if doc.block_modules:
                profile_name = f"Custom Profile for {doc.target_user}"
                blocked = [row.module for row in doc.block_modules]

                all_modules = [m.name for m in frappe.get_all("Module Def")]
                allowed_modules = [m for m in all_modules if m not in blocked]

                if frappe.db.exists("Module Profile", profile_name):
                    profile = frappe.get_doc("Module Profile", profile_name)
                    profile.modules = [{"module": m} for m in allowed_modules]
                    profile.save()
                else:
                    profile = frappe.get_doc({
                        "doctype": "Module Profile",
                        "profile_name": profile_name,
                        "modules": [{"module": m} for m in allowed_modules]
                    })
                    profile.insert(ignore_permissions=True)

                user.module_profile = profile_name
            else:
                user.module_profile = None

        # ===== Sync Permissions from user_permission_table to User Permission =====

        # 1. Fetch current User Permissions for this user
        existing_perms = frappe.get_all(
            "User Permission",
            filters={"user": doc.target_user},
            fields=["name", "allow", "for_value", "applicable_for", "is_default", "apply_to_all_doctypes", "hide_descendants"]
        )

        # Convert existing perms to dict keyed by (allow, for_value)
        existing_perms_map = {
            (perm['allow'], perm['for_value']): perm for perm in existing_perms
        }

        # 2. Prepare new permissions from the user_permission_table (which is a child table in doc)
        # I'm assuming your child table fieldname is "user_permission_table"
        new_perms_list = doc.user_permission_table if hasattr(doc, 'user_permission_table') else []

        # Convert new perms to dict keyed by (allow_doc, for_value)
        new_perms_map = {
            (row.allow_doc, row.for_value): row for row in new_perms_list
        }

        # 3. Identify perms to delete (in existing but not in new)
        to_delete = [perm['name'] for key, perm in existing_perms_map.items() if key not in new_perms_map]

        # 4. Identify perms to add (in new but not in existing)
        to_add = [row for key, row in new_perms_map.items() if key not in existing_perms_map]

        # 5. Identify perms to update (in both, but with differences)
        to_update = []
        for key in set(existing_perms_map.keys()) & set(new_perms_map.keys()):
            existing = existing_perms_map[key]
            new = new_perms_map[key]
            # Check if any field changed - add more fields as needed
            fields_to_check = ['is_default', 'apply_to_all_doctypes', 'applicable_for', 'hide_descendants']
            changed = False
            for f in fields_to_check:
                if getattr(new, f, None) != existing.get(f):
                    changed = True
                    break
            if changed:
                to_update.append((existing['name'], new))

        # 6. Perform deletions
        for name in to_delete:
            frappe.delete_doc("User Permission", name, ignore_permissions=True)

        # 7. Perform additions
        for row in to_add:
            perm_doc = frappe.get_doc({
                "doctype": "User Permission",
                "user": doc.target_user,
                "allow": row.allow_doc,
                "for_value": row.for_value,
                "is_default": row.is_default,
                "apply_to_all_doctypes": row.apply_to_all_doctypes,
                "applicable_for": row.applicable_for,
                "hide_descendants": row.hide_descendants
            })
            perm_doc.insert(ignore_permissions=True)

        # 8. Perform updates
        for name, new_row in to_update:
            perm_doc = frappe.get_doc("User Permission", name)
            perm_doc.is_default = new_row.is_default
            perm_doc.apply_to_all_doctypes = new_row.apply_to_all_doctypes
            perm_doc.applicable_for = new_row.applicable_for
            perm_doc.hide_descendants = new_row.hide_descendants
            perm_doc.save(ignore_permissions=True)

        # Save the user doc
        user.save(ignore_permissions=True)

        # Update status of User Access Request
        frappe.db.set_value("User Access Request", docname, "status", "Applied")
        frappe.db.commit()

        return {
            "status": "success",
            "message": f"User {doc.target_user} roles, modules, and permissions updated successfully."
        }

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "edit_user_role_and_module")
        return {
            "status": "error",
            "message": str(e)
        }
