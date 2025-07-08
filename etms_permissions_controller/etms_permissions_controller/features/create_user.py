import frappe
import json

@frappe.whitelist()
def create_user_from_access_request(docname):
    doc = frappe.get_doc("User Access Request", docname)

    # تحويل الحقول اللي بتكون نص JSON لقوائم
    roles_data = []
    modules_data = []
    try:
        if doc.roles_data:
            roles_data = json.loads(doc.roles_data)
    except:
        roles_data = []

    try:
        if doc.modules_data:
            modules_data = json.loads(doc.modules_data)
    except:
        modules_data = []

    # جلب البيانات من الحقول
    email = doc.nu_email
    first_name = doc.nu_first_name
    middle_name = getattr(doc, "nu_middle_name", "") or ""
    last_name = getattr(doc, "nu_last_name", "") or ""
    language = getattr(doc, "nu_language", None)
    time_zone = getattr(doc, "nu_time_zone", None)
    send_welcome_email = getattr(doc, "nu_send_welcome_email", 0)

    role_profile_name = getattr(doc, "role_profile_name", None)
    module_profile = getattr(doc, "module_profile", None)

    # لو المستخدم موجود
    if frappe.db.exists("User", email):
        frappe.msgprint(f"User {email} already exists.")
        return

    # انشاء كلمة سر مؤقتة
    password = frappe.generate_hash(length=10)

    # تحضير مستند المستخدم
    user_doc = frappe.get_doc({
        "doctype": "User",
        "email": email,
        "first_name": first_name,
        "middle_name": middle_name,
        "last_name": last_name,
        "language": language,
        "time_zone": time_zone,
        "send_welcome_email": send_welcome_email,
        "new_password": password,
        "role_profile_name": role_profile_name if role_profile_name else None,
        "module_profile": module_profile if module_profile else None
    })

    # اضافة ال Roles اذا مفيش role_profile_name
    if not role_profile_name and roles_data:
        for role in roles_data:
            user_doc.append("roles", {"role": role})

    user_doc.insert()
    frappe.db.commit()

    # اضافة حجب الموديولات (Block Modules) اذا modules_data موجودة
    if modules_data:
        all_modules = frappe.get_all("Module Def", pluck="name")
        blocked_modules = [m for m in all_modules if m not in modules_data]

        user_doc = frappe.get_doc("User", email)
        user_doc.set("block_modules", [])
        for mod in blocked_modules:
            user_doc.append("block_modules", {"module": mod})

        user_doc.save()
        frappe.db.commit()

    frappe.msgprint(f"User {email} created successfully. Temporary password: {password}")
