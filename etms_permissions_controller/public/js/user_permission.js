frappe.ui.form.on('User Permission', {
    onload: function (frm) {
        if (frm.doc.custom_created_via_user_access_request) {
            frm.set_intro("This User Permission was created automatically through a User Access Request. Manual edits or deletion are not permitted.");
            frm.disable_form();
        } else if (frm.doc.custom_updated_by_user_access_request) {
            frm.set_intro("This User Permission was updated via a User Access Request. Manual edits or deletion are not permitted.");
            frm.disable_form();
        }
    }
});
