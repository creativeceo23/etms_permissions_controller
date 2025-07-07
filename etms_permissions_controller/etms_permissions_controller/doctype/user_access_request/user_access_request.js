frappe.ui.form.on('User Access Request', {
    onload: function (frm) {
        frm.can_edit_roles = true;

        // Reset roles editor لو الفورم جديد
        if (frm.is_new() && frm.roles_editor) {
            frm.roles_editor.reset();
        }

        // الشرط لتفعيل المحررين فقط في السيناريو المطلوب
        if (
            frm.can_edit_roles &&
            !frm.is_new() &&
            frm.doc.request_type === "Change Existing User" &&
            frm.doc.change_type === "Edit User Data / Roles"
        ) {
            // ✅ محرر الأدوار
            if (!frm.roles_editor) {
                const role_area = $('<div class="role-editor">').appendTo(frm.fields_dict.roles_html.wrapper);
                frm.roles_editor = new frappe.RoleEditor(
                    role_area,
                    frm,
                    frm.doc.role_profiles && frm.doc.role_profiles.length ? 1 : 0
                );
            } else {
                frm.roles_editor.show();
            }

            // ✅ محرر الموديولات
            if (!frm.module_editor) {
                const module_area = $('<div class="module-editor">').appendTo(frm.fields_dict.modules_html.wrapper);

                // ضمان block_modules فيها كل الموديولات عشان يظهرو unchecked
                if (!Array.isArray(frm.doc.block_modules) || !frm.doc.block_modules.length) {
                    frm.clear_table("block_modules");

                    (frm.doc.__onload.all_modules || []).forEach(module_name => {
                        let row = frm.add_child("block_modules");
                        row.module = module_name;
                    });

                    frm.refresh_field("block_modules");
                }

                // إنشاء محرر الموديولات
                if (typeof ModuleEditor !== "undefined") {
                    frm.module_editor = new ModuleEditor(frm, module_area);
                } else if (typeof frappe.ModuleEditor !== "undefined") {
                    frm.module_editor = new frappe.ModuleEditor(frm, module_area);
                } else {
                    console.warn("ModuleEditor class not found");
                }
            } else {
                frm.module_editor.show();
            }
        }
    },

    // تحميل الأدوار من role_profile
    role_profile_name: function (frm) {
        if (frm.doc.role_profile_name) {
            frappe.call({
                method: "frappe.core.doctype.user.user.get_role_profile",
                args: {
                    role_profile: frm.doc.role_profile_name,
                },
                callback: function (data) {
                    frm.set_value("roles", []);
                    (data.message || []).forEach(role_data => {
                        let d = frm.add_child("roles");
                        d.role = role_data.role;
                    });
                    frm.roles_editor && frm.roles_editor.show();
                },
            });
        }
    },

    // تحميل block_modules من module_profile
    module_profile: function (frm) {
        if (frm.doc.module_profile) {
            frappe.call({
                method: "frappe.core.doctype.user.user.get_module_profile",
                args: {
                    module_profile: frm.doc.module_profile,
                },
                callback: function (data) {
                    frm.set_value("block_modules", []);
                    (data.message || []).forEach(mod => {
                        let d = frm.add_child("block_modules");
                        d.module = mod.module;
                    });
                    frm.module_editor && frm.module_editor.show();
                },
            });
        }
    }
});
