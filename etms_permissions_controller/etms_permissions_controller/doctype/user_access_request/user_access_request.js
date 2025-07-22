// Copyright(c) 2025, Ebkar and contributors
// For license information, please see license.txt

frappe.ui.form.on('User Access Request', {
    refresh: function (frm) {
        // Clear all existing buttons first
        frm.clear_custom_buttons();

        // If status is Rejected, show no buttons
        if (frm.doc.status === "Rejected") {
            return;
        }

        // Show action buttons only for Approved status
        if (frm.doc.status === "Approved") {
            // Request Type Actions
            if (frm.doc.request_type === "New User") {
                frm.add_custom_button(__("Create User"), function () {
                    create_user(frm);
                }, __('Actions'));
            }
            else if (frm.doc.request_type === "Change Existing User") {
                switch (frm.doc.change_type) {
                    case "Edit User Data / Roles":
                        frm.add_custom_button(__("Update User"), function () {
                            update_existing_user(frm);
                        }, __('Actions'));
                        break;

                    case "Deactivate User":
                        frm.add_custom_button(__("Deactivate User"), function () {
                            deactivate_user(frm);
                        }, __('Actions'));
                        break;

                    case "Password Reset":
                        frm.add_custom_button(__("Reset Password"), function () {
                            reset_user_password(frm);
                        }, __('Actions'));
                        break;

                }
            }
        }

        // Status Transition Buttons
        switch (frm.doc.status) {
            case "Draft":
                frm.add_custom_button(__("Submit for Approval"), function () {
                    set_status(frm, "Submitted for Approval");
                }, __('Workflow'));
                break;

            case "Submitted for Approval":
                if (frappe.user.has_role("ETMS Profile-Perms Manager")) {

                    frm.add_custom_button(__("Approve"), function () {
                        set_status(frm, "Approved");
                    }, __('Workflow'));

                    frm.add_custom_button(__("Reject"), function () {
                        set_status(frm, "Rejected");
                    }, __('Workflow'));
                }
                break;
        }
    },

    onload: function (frm) {
        // Initialize editors exactly like core User doctype
        if (frm.fields_dict.roles_html) {
            const role_area = $('<div class="role-editor">').appendTo(frm.fields_dict.roles_html.wrapper);
            frm.roles_editor = new frappe.RoleEditor(role_area, frm);
        }

        if (frm.fields_dict.modules_html) {
            const module_area = $('<div class="module-editor">').appendTo(frm.fields_dict.modules_html.wrapper);
            frm.module_editor = new frappe.ModuleEditor(frm, module_area);
        }

        // Load saved data if exists
        if (frm.doc.roles_data) {
            try {
                const roles = JSON.parse(frm.doc.roles_data);
                frm.roles_editor.multicheck.set_checked_options(roles);
            } catch (e) {
                console.error("Error loading roles:", e);
            }
        }

        if (frm.doc.modules_data) {
            try {
                const modules = JSON.parse(frm.doc.modules_data);
                frm.module_editor.multicheck.set_checked_options(modules);
            } catch (e) {
                console.error("Error loading modules:", e);
            }
        }

        // Setup email validation (your existing implementation)
        setup_email_validation(frm);
    },

    validate: function (frm) {
        // Save role selections
        if (frm.roles_editor) {
            const roles = frm.roles_editor.get_roles().checked_roles || [];
            frm.set_value("roles_data", JSON.stringify(roles));
        }

        // Save module selections
        if (frm.module_editor) {
            const modules = frm.module_editor.multicheck.get_checked_options();
            if (!modules || modules.length === 0) {
                frappe.throw(__("Please select at least one module"));
            }
            frm.set_value("modules_data", JSON.stringify(modules));
        }
    },

    // Exactly like core User implementation
    module_profile: function (frm) {
        if (frm.doc.module_profile) {
            frappe.call({
                method: "frappe.core.doctype.user.user.get_module_profile",
                args: { module_profile: frm.doc.module_profile },
                callback: function (data) {
                    frm.set_value("block_modules", []);
                    $.each(data.message || [], function (i, v) {
                        let d = frm.add_child("block_modules");
                        d.module = v.module;
                    });
                    frm.module_editor && frm.module_editor.show();
                }
            });
        }
    },

    // Exactly like core User implementation
    role_profile_name: function (frm) {
        if (frm.doc.role_profile_name) {
            frappe.call({
                method: "frappe.core.doctype.user.user.get_role_profile",
                args: { role_profile: frm.doc.role_profile_name },
                callback: function (data) {
                    frm.set_value("roles", []);
                    $.each(data.message || [], function (i, v) {
                        var d = frm.add_child("roles");
                        d.role = v.role;
                    });
                    frm.roles_editor.show();
                }
            });
        }
    }
});

// Your existing email validation function
function setup_email_validation(frm) {
    const email_field = frm.get_field('nu_email');
    if (!email_field) return;

    $(email_field.input).on('blur', function () {
        const email = $(this).val();
        const isValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);

        if (email && !isValid) {
            $(this).css('border-color', 'red');
            frappe.msgprint({
                title: __('Invalid Email'),
                message: __('Please enter a valid email address'),
                indicator: 'red'
            });
        } else {
            $(this).css('border-color', '');
        }
    });
}


function set_status(frm, new_status) {
    frappe.call({
        method: "frappe.client.set_value",
        args: {
            doctype: frm.doctype,
            name: frm.docname,
            fieldname: "status",
            value: new_status
        },
        callback: function (r) {
            if (!r.exc) {
                frm.reload_doc();
                frappe.show_alert(__("Status changed to {0}", [new_status]));
            }
        }
    });
}

function create_user(frm) {
    // Validate email format
    const email = frm.doc.nu_email || "";
    const email_pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

    if (!email_pattern.test(email)) {
        frappe.msgprint({
            title: __('Error'),
            message: __('Please enter a valid email address'),
            indicator: 'red'
        });
        return;
    }

    // Validate required fields
    if (!frm.doc.nu_first_name) {
        frappe.msgprint({
            title: __('Error'),
            message: __('First name is required'),
            indicator: 'red'
        });
        return;
    }

    frappe.confirm(
        __('Are you sure you want to create this user?'),
        function () {
            frappe.call({
                method: "etms_permissions_controller.features.create_user.create_user_from_access_request",
                args: {
                    docname: frm.doc.name
                },
                callback: function (r) {
                    if (r.exc) {
                        frappe.msgprint({
                            title: __('Error'),
                            message: __('User creation failed'),
                            indicator: 'red'
                        });
                    } else {
                        frappe.msgprint({
                            title: __('Success'),
                            message: __('User created successfully') + '<br><br>' +
                                __('Username') + ': ' + r.message.user + '<br>' +
                                __('Password') + ': ' + r.message.password,
                            indicator: 'green'
                        });
                        frm.refresh();
                    }
                },
                freeze: true,
                freeze_message: __('Creating user...')
            });
        }
    );
}

function deactivate_user(frm) {
    // First validate that we have a target user
    if (!frm.doc.target_user) {
        frappe.msgprint({
            title: __('Error'),
            message: __('No target user specified in this request'),
            indicator: 'red'
        });
        return;
    }

    frappe.confirm(
        __('Are you sure you want to deactivate user {0}?', [frm.doc.target_user]),
        function () {
            frappe.call({
                method: "etms_permissions_controller.etms_permissions_controller.features.deactivate_user.deactivate_user_from_access_request",
                args: {
                    docname: frm.doc.name
                },
                callback: function (r) {
                    if (r.exc) {
                        frappe.msgprint({
                            title: __('Error'),
                            message: __('User deactivation failed'),
                            indicator: 'red'
                        });
                    } else {
                        frappe.msgprint({
                            title: __('Success'),
                            message: r.message.message || __('User deactivated successfully'),
                            indicator: 'green'
                        });
                        frm.reload_doc();
                    }
                },
                freeze: true,
                freeze_message: __('Deactivating user...')
            });
        }
    );
}

function update_existing_user(frm) {
    if (!frm.doc.target_user) {
        frappe.msgprint({
            title: __('Error'),
            message: __('No target user specified in this request'),
            indicator: 'red'
        });
        return;
    }

    frappe.confirm(
        __('Are you sure you want to apply these changes to user {0}?', [frm.doc.target_user]),
        function () {
            frappe.call({
                method: "etms_permissions_controller.etms_permissions_controller.features.edit_user_roles_modules.edit_user_role_and_module",
                args: {
                    docname: frm.doc.name
                },
                callback: function (r) {
                    if (r.exc) {
                        frappe.msgprint({
                            title: __('Error'),
                            message: __('Update failed'),
                            indicator: 'red'
                        });
                    } else {
                        frappe.msgprint({
                            title: __('Success'),
                            message: r.message.message || __('User updated successfully'),
                            indicator: 'green'
                        });
                        frm.reload_doc();
                    }
                },
                freeze: true,
                freeze_message: __('Applying changes...')
            });
        }
    );
}


function reset_user_password(frm) {
    // Validate all required fields
    if (!frm.doc.target_user) {
        frappe.msgprint({
            title: __('Error'),
            message: __('No target user specified in this request'),
            indicator: 'red'
        });
        return;
    }

    if (!frm.doc.new_password) {
        frappe.msgprint({
            title: __('Error'),
            message: __('New password is required'),
            indicator: 'red'
        });
        frm.set_focus('new_password');
        return;
    }

    if (!frm.doc.confirm_new_password) {
        frappe.msgprint({
            title: __('Error'),
            message: __('Please confirm the new password'),
            indicator: 'red'
        });
        frm.set_focus('confirm_new_password');
        return;
    }

    if (frm.doc.new_password !== frm.doc.confirm_new_password) {
        frappe.msgprint({
            title: __('Error'),
            message: __('New password and confirmation password do not match'),
            indicator: 'red'
        });
        // Clear the confirmation field to force re-entry
        frm.set_value('confirm_new_password', '');
        frm.set_focus('confirm_new_password');
        return;
    }

    // Password strength validation
    if (frm.doc.new_password.length < 8) {
        frappe.msgprint({
            title: __('Error'),
            message: __('Password must be at least 8 characters long'),
            indicator: 'red'
        });
        return;
    }

    frappe.confirm(
        __('Are you sure you want to reset password for user {0}?', [frm.doc.target_user]),
        function () {
            frappe.call({
                method: "etms_permissions_controller.etms_permissions_controller.features.password_reset.reset_user_password_from_access_request",
                args: {
                    docname: frm.doc.name
                },
                callback: function (r) {
                    if (r.exc) {
                        frappe.msgprint({
                            title: __('Error'),
                            message: __('Password reset failed: {0}', [r.message.message || '']),
                            indicator: 'red'
                        });
                    } else {
                        frappe.msgprint({
                            title: __('Success'),
                            message: r.message.message || __('Password reset successfully'),
                            indicator: 'green'
                        });
                        // Don't clear password fields as requested
                        frm.refresh_fields();
                        frm.reload_doc();
                    }
                },
                freeze: true,
                freeze_message: __('Resetting password...')
            });
        }
    );
}