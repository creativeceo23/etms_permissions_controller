import frappe
from frappe import _
from frappe.utils.password import update_password

@frappe.whitelist()
def reset_user_password_from_access_request(docname):
    try:
        access_request = frappe.get_doc("User Access Request", docname)

        if not access_request.target_user:
            frappe.throw(_("Target user not set."))

        # هنا استخدم get_password بدل الوصول المباشر للحقل
        new_pwd = access_request.get_password("new_password")

        if not new_pwd:
            frappe.throw(_("New password not provided."))

        if access_request.status != "Approved":
            frappe.throw(_("Access request must be approved first."))

        user = frappe.get_doc("User", access_request.target_user)
        if not user.enabled:
            frappe.throw(_("User is disabled."))

        update_password(user=access_request.target_user, pwd=new_pwd, logout_all_sessions=True)

        user.add_comment("Comment", f"Password reset via access request {docname}")
        access_request.db_set("status", "Applied")

        frappe.db.commit()

        return {"success": True, "message": "Password updated successfully"}

    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(frappe.get_traceback(), "Password reset failed")
        return {"success": False, "message": str(e)}
