# etms_permissions_controller/features/deactivate_user.py
import frappe
from frappe.utils.password import get_decrypted_password


@frappe.whitelist()
def deactivate_user_from_access_request(docname):
    """
    Deactivate a user based on an approved User Access Request
    
    Args:
        docname (str): Name of the User Access Request document

    """



    try:
        # Get the access request document
        access_request = frappe.get_doc("User Access Request", docname)

        
        if not access_request.targrt_user:
            
            frappe.throw("No target user specified in the request")
            
        if access_request.status != "Approved":
            frappe.throw("Only approved requests can be processed")
            
        # Get the user document
        user = frappe.get_doc("User", access_request.targrt_user)
        
        if not user.enabled:
            frappe.msgprint(f"User {user.name} is already deactivated")
            return
            
        # Deactivate the user
        user.enabled = 0
        user.save(ignore_permissions=True)
        
        # Add a comment to the user document
        user.add_comment("Comment", f"User deactivated via Access Request: {access_request.name}")
        
        # Update the access request status
        frappe.db.set_value("User Access Request", docname, "status", "Applied")
        
        frappe.db.commit()
        return {
            "success": True,
            "message": f"User {user.name} has been deactivated successfully"
        }
        
    except Exception as e:
        frappe.db.rollback()
        frappe.log_error(f"Error deactivating user from access request {docname}: {str(e)}")
        return {
            "success": False,
            "message": str(e)
        }