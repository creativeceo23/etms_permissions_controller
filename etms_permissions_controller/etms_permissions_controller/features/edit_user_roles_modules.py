import frappe
from frappe import _

@frappe.whitelist()
def edit_user_role_and_module(docname):
    try:
        doc = frappe.get_doc("User Access Request", docname)
        user = frappe.get_doc("User", doc.target_user)
        user.flags.ignore_permissions = True

        changed_fields = []
        permission_changes = {"added": 0, "removed": 0, "updated": 0}

        # ==== 1. Basic Info ====
        if doc.change_type == "Edit User Data / Roles":
            if doc.e_first_name and user.first_name != doc.e_first_name:
                user.first_name = doc.e_first_name
                changed_fields.append("first name")
            elif doc.r_first_name and user.first_name != doc.r_first_name:
                user.first_name = doc.r_first_name
                changed_fields.append("first name")

            if doc.e_middle_name and user.middle_name != doc.e_middle_name:
                user.middle_name = doc.e_middle_name
                changed_fields.append("middle name")
            elif doc.r_middle_name and user.middle_name != doc.r_middle_name:
                user.middle_name = doc.r_middle_name
                changed_fields.append("middle name")

            if doc.e_last_name and user.last_name != doc.e_last_name:
                user.last_name = doc.e_last_name
                changed_fields.append("last name")
            elif doc.r_last_name and user.last_name != doc.r_last_name:
                user.last_name = doc.r_last_name
                changed_fields.append("last name")

            if doc.e_language and user.language != doc.e_language:
                user.language = doc.e_language
                changed_fields.append("language")
            elif doc.r_language and user.language != doc.r_language:
                user.language = doc.r_language
                changed_fields.append("language")

            if doc.e_time_zone and user.time_zone != doc.e_time_zone:
                user.time_zone = doc.e_time_zone
                changed_fields.append("time zone")
            elif doc.r_time_zone and user.time_zone != doc.r_time_zone:
                user.time_zone = doc.r_time_zone
                changed_fields.append("time zone")

        # ==== 2. Roles ====
        role_changed = False
        if doc.has_value_changed("role_profile_name") or doc.has_value_changed("roles"):
            if doc.role_profile_name != user.role_profile_name:
                role_changed = True
            elif not doc.role_profile_name:
                current_roles = {r.role for r in user.roles}
                new_roles = {r.role for r in doc.roles}
                if current_roles != new_roles:
                    role_changed = True

        if role_changed:
            if doc.role_profile_name:
                user.role_profile_name = doc.role_profile_name
                user.roles = []
                changed_fields.append("role profile")
            else:
                user.role_profile_name = None
                user.roles = []
                for r in doc.roles:
                    user.append("roles", {"role": r.role})
                if doc.roles:
                    changed_fields.append(f"{len(doc.roles)} direct roles")

        # ==== 3. Module Profile / Block Modules ====
        module_changed = False
        if doc.has_value_changed("module_profile") or doc.has_value_changed("block_modules"):
            if doc.module_profile:
                if user.module_profile != doc.module_profile:
                    user.module_profile = doc.module_profile
                    user.block_modules = []
                    changed_fields.append("module profile")
                    module_changed = True
            else:
                if doc.block_modules:
                    profile_name = f"Custom Profile for {doc.target_user}"
                    blocked_modules = {row.module for row in doc.block_modules}
                    all_modules = {m.name for m in frappe.get_all("Module Def")}
                    allowed_modules = sorted(list(all_modules - blocked_modules))

                    if frappe.db.exists("Module Profile", profile_name):
                        profile = frappe.get_doc("Module Profile", profile_name)
                        current_allowed = sorted([row.module for row in profile.modules])
                        if current_allowed != allowed_modules:
                            profile.modules = [{"module": m} for m in allowed_modules]
                            profile.save(ignore_permissions=True)
                            changed_fields.append("updated custom module profile")
                    else:
                        profile = frappe.get_doc({
                            "doctype": "Module Profile",
                            "profile_name": profile_name,
                            "modules": [{"module": m} for m in allowed_modules]
                        })
                        profile.insert(ignore_permissions=True)
                        changed_fields.append("created custom module profile")

                    if user.module_profile != profile_name:
                        user.module_profile = profile_name
                        changed_fields.append("module profile")
                        module_changed = True
                else:
                    if user.module_profile:
                        user.module_profile = None
                        changed_fields.append("removed module profile")
                        module_changed = True

        # ==== 4. User Permissions ====
        if doc.has_value_changed("user_permission_table"):
            existing_perms = frappe.get_all(
                "User Permission",
                filters={"user": doc.target_user},
                fields=["name", "allow", "for_value", "is_default", 
                        "apply_to_all_doctypes", "applicable_for", "hide_descendants"]
            )
            existing_map = {(p['allow'], p['for_value']): p for p in existing_perms}
            new_perms = doc.user_permission_table
            new_map = {(p.allow_doc, p.for_value): p for p in new_perms}

            to_delete = [p['name'] for k, p in existing_map.items() if k not in new_map]
            to_add = [p for k, p in new_map.items() if k not in existing_map]
            to_update = []

            for key in set(existing_map.keys()) & set(new_map.keys()):
                existing = existing_map[key]
                new = new_map[key]
                if (existing['is_default'] != new.is_default or
                    existing['apply_to_all_doctypes'] != new.apply_to_all_doctypes or
                    existing['applicable_for'] != new.applicable_for or
                    existing['hide_descendants'] != new.hide_descendants):
                    to_update.append((existing['name'], new))

            for name in to_delete:
                perm_doc = frappe.get_doc("User Permission", name)
                # لو واحدة من الفلاغات true، خليه false
                changed = False
                if perm_doc.custom_created_via_user_access_request:
                    perm_doc.custom_created_via_user_access_request = False
                    changed = True
                if perm_doc.custom_updated_by_user_access_request:
                    perm_doc.custom_updated_by_user_access_request = False
                    changed = True

                if changed:
                    perm_doc.save(ignore_permissions=True)

                # بعد التحديث (لو حصل)، امسح السجل
                frappe.delete_doc("User Permission", name, ignore_permissions=True)
                permission_changes["removed"] += 1


            for p in to_add:
                frappe.get_doc({
                    "doctype": "User Permission",
                    "user": doc.target_user,
                    "allow": p.allow_doc,
                    "for_value": p.for_value,
                    "is_default": p.is_default,
                    "apply_to_all_doctypes": p.apply_to_all_doctypes,
                    "applicable_for": p.applicable_for,
                    "hide_descendants": p.hide_descendants,
                    "custom_created_via_user_access_request": 1
                }).insert(ignore_permissions=True)
                permission_changes["added"] += 1

            for name, new_p in to_update:
                perm = frappe.get_doc("User Permission", name)
                perm.update({
                    "is_default": new_p.is_default,
                    "apply_to_all_doctypes": new_p.apply_to_all_doctypes,
                    "applicable_for": new_p.applicable_for,
                    "hide_descendants": new_p.hide_descendants,
                    "custom_updated_by_user_access_request": 1
                })
                perm.save(ignore_permissions=True)
                permission_changes["updated"] += 1

            if any(permission_changes.values()):
                perm_change_desc = []
                if permission_changes["added"]:
                    perm_change_desc.append(f"{permission_changes['added']} added")
                if permission_changes["removed"]:
                    perm_change_desc.append(f"{permission_changes['removed']} removed")
                if permission_changes["updated"]:
                    perm_change_desc.append(f"{permission_changes['updated']} updated")
                changed_fields.append(f"permissions ({', '.join(perm_change_desc)})")

        # ==== 5. Final Save ====
        if changed_fields:
            user.save(ignore_permissions=True)
            change_details = "\n".join(f"- {field.capitalize()}" for field in changed_fields)
            comment = _("User updated via Access Request {0}:\n{1}").format(
                frappe.bold(docname), change_details
            )
            user.add_comment("Comment", comment)

            frappe.db.set_value("User Access Request", docname, "status", "Applied")
            frappe.db.commit()

            return {
                "status": "success",
                "message": _("Successfully updated user {0}").format(doc.target_user),
                "changed_fields": changed_fields,
                "permission_changes": permission_changes
            }
        else:
            return {
                "status": "success",
                "message": _("No changes detected for user {0}").format(doc.target_user),
                "changed_fields": [],
                "permission_changes": {"added": 0, "removed": 0, "updated": 0}
            }

    except Exception as e:
        frappe.log_error(
            title=_("User Access Request Failed"),
            message=frappe.get_traceback()
        )
        return {
            "status": "error",
            "message": _("Failed to update user: {0}").format(str(e))
        }
