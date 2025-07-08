frappe.ui.form.on('User Access Request', {
    refresh: function (frm) {
        frm.add_custom_button("Create User", function () {
            const email = frm.doc.nu_email || "";
            const email_pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            if (!email_pattern.test(email)) {
                frappe.msgprint({
                    title: __('خطأ'),
                    message: __('Please enter a valid email address before creating the user.'),
                    indicator: 'red'
                });

                const email_input = frm.get_field("nu_email").input;
                $(email_input).css("border-color", "red");

                return; 
            }

            // ✅ لو الإيميل صحيح شيل اللون الأحمر
            const email_input = frm.get_field("nu_email").input;
            $(email_input).css("border-color", "");

            // ✅ استدعاء الميثود
            frappe.call({
                method: "etms_permissions_controller.etms_permissions_controller.features.create_user.create_user_from_access_request",
                args: { docname: frm.doc.name },
                callback: function (r) {
                    if (!r.exc) {
                        frappe.msgprint("✔️ تم تشغيل إنشاء المستخدم.");
                    }
                }
            });
        });
    },
    onload: function (frm) {
        frappe.after_ajax(() => {
            const has_roles_data = !!frm.doc.roles_data;
            const has_modules_data = !!frm.doc.modules_data;

            if (!frm.roles_editor) {
                const role_area = $('<div class="role-editor">').appendTo(frm.fields_dict.roles_html.wrapper);
                frm.roles_editor = new frappe.RoleEditor(role_area, frm);
            }

            if (!frm.module_editor) {
                const module_area = $('<div class="module-editor">').appendTo(frm.fields_dict.modules_html.wrapper);
                frm.module_editor = new frappe.ModuleEditor(frm, module_area);
            }

            if (has_roles_data) {
                try {
                    const roles = JSON.parse(frm.doc.roles_data);
                    frm.roles_editor.multicheck.set_checked_options(roles);
                } catch (e) {
                    console.error("❌ Failed to parse roles_data:", e);
                }
            }

            if (has_modules_data) {
                try {
                    const modules = JSON.parse(frm.doc.modules_data);
                    const selected = modules.map(m => m.module);
                    frm.module_editor.multicheck.set_checked_options(selected);
                    setTimeout(() => frm.module_editor.show(), 100);
                } catch (e) {
                    console.error("❌ Failed to parse modules_data:", e);
                }
            }
        });

        const email_input = frm.get_field('nu_email').input;

        email_input.addEventListener('blur', function () {
            let email = email_input.value || "";
            let email_pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

            if (email && !email_pattern.test(email)) {
                $(email_input).css('border-color', 'red');

                setTimeout(() => {
                    frappe.msgprint({
                        title: __('خطأ'),
                        message: __('يرجى إدخال بريد إلكتروني صحيح'),
                        indicator: 'red'
                    });
                }, 100);
            } else {
                $(email_input).css('border-color', '');
            }
        });
    
    },


    validate: function (frm) {

        if (frm.roles_editor) {
            const roles = frm.roles_editor.get_roles();
            frm.set_value("roles_data", JSON.stringify(roles.checked_roles || []));
        }

        if (frm.module_editor) {
            const selected_modules = frm.module_editor.multicheck.get_checked_options();
            if (!selected_modules || selected_modules.length === 0) {
                frappe.throw("⚠️ يجب تحديد على الأقل موديول واحد.");
            }

            frm.set_value("modules_data", JSON.stringify(selected_modules));
        }
    },

    role_profile_name: function (frm) {
        if (frm.doc.role_profile_name) {
            frappe.call({
                method: "frappe.core.doctype.user.user.get_role_profile",
                args: { role_profile: frm.doc.role_profile_name },
                callback: function (data) {
                    frm.set_value("roles", []);
                    let roles = [];
                    $.each(data.message || [], function (i, v) {
                        var d = frm.add_child("roles");
                        d.role = v.role;
                        roles.push(v.role);
                    });

                    frm._role_profile_backup = roles;

                    frm.roles_editor.multicheck.set_checked_options(roles);
                    frm.roles_editor.show();

                    $(frm.fields_dict.roles_html.wrapper).find("input").prop("disabled", true);
                }
            });
        } else {
            if (frm._role_profile_backup) {
                frm.roles_editor.multicheck.set_checked_options(frm._role_profile_backup);
            }
            $(frm.fields_dict.roles_html.wrapper).find("input").prop("disabled", false);
        }
    },


    module_profile: function (frm) {
        if (frm.doc.module_profile) {
            frappe.call({
                method: "frappe.core.doctype.user.user.get_module_profile",
                args: { module_profile: frm.doc.module_profile },
                callback: function (data) {
                    frm.set_value("block_modules", []);
                    let modules = [];

                    $.each(data.message || [], function (i, v) {
                        let d = frm.add_child("block_modules");
                        d.module = v.module;
                        modules.push(v.module);
                    });

                    frm._module_profile_backup = modules;

                    frm.module_editor.multicheck.set_checked_options(modules);
                    frm.module_editor.show();

                    $(frm.fields_dict.modules_html.wrapper).find("input").prop("disabled", true);
                }
            });
        } else {
            if (frm._module_profile_backup) {
                frm.module_editor.multicheck.set_checked_options(frm._module_profile_backup);
            }
            $(frm.fields_dict.modules_html.wrapper).find("input").prop("disabled", false);
        }
    },


});
