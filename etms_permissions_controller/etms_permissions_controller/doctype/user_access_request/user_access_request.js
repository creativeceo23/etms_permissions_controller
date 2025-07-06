// Copyright (c) 2025, Ebkar and contributors
// For license information, please see license.txt

frappe.ui.form.on('User Access Request', {
    onload: function (frm) {

        frm.can_edit_roles = true;

        if (frm.is_new() && frm.roles_editor) {
            frm.roles_editor.reset();
        }

        if (frm.can_edit_roles ) {
            // إنشاء محرر الأدوار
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

            // إنشاء محرر الموديولات
            if (!frm.module_editor) {
                const module_area = $('<div class="module-editor">').appendTo(frm.fields_dict.modules_html.wrapper);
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

    role_profile_name: function (frm) {
        if (frm.doc.role_profile_name) {
            frappe.call({
                method: "frappe.core.doctype.user.user.get_role_profile",
                args: {
                    role_profile: frm.doc.role_profile_name,
                },
                callback: function (data) {
                    frm.set_value("roles", []);
                    $.each(data.message || [], function (i, v) {
                        var d = frm.add_child("roles");
                        d.role = v.role;
                    });
                    frm.roles_editor.show();
                },
            });
        }
    },
    module_profile: function (frm) {
        if (frm.doc.module_profile) {
            frappe.call({
                method: "frappe.core.doctype.user.user.get_module_profile",
                args: {
                    module_profile: frm.doc.module_profile,
                },
                callback: function (data) {
                    frm.set_value("block_modules", []);
                    (data.message || []).forEach(v => {
                        let d = frm.add_child("block_modules");
                        d.module = v.module;
                    });
                    frm.module_editor && frm.module_editor.show();
                },
            });
        }
    }
});
