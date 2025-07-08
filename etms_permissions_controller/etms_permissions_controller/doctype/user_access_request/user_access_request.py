# Copyright (c) 2025, Ebkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

STANDARD_USERS = ["Administrator", "Guest"]

class UserAccessRequest(Document):

        
    def onload(self):
        all_modules = frappe.get_all(
            "Module Def",
            filters={"restrict_to_domain": ("in", [None, ""])} ,
            fields=["name"]
        )
        module_names = [m.name for m in all_modules]

        # ✨ بس نعمل تحميل افتراضي لو الجدول فاضي ومفيش module_profile
        if not self.module_profile and not self.block_modules:
            self.set("block_modules", [{"module": m} for m in module_names])

        self.set_onload("all_modules", module_names)
