# Copyright (c) 2025, Ebkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

STANDARD_USERS = ["Administrator", "Guest"]

class UserAccessRequest(Document):
    def onload(self):
        all_modules = frappe.get_all(
            "Module Def",
            filters={"restrict_to_domain": ("in", [None, ""])},
            fields=["name"]
        )
        self.set_onload("all_modules", [m.name for m in all_modules])
