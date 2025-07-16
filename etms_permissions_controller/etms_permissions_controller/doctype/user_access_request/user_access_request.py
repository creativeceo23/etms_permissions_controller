# Copyright (c) 2025, Ebkar and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class UserAccessRequest(Document):
    def onload(self):
        # Set modules directly in onload_data
        from frappe.config import get_modules_from_all_apps
        modules = sorted({m.get("module_name") for m in get_modules_from_all_apps()})
        self.set_onload('all_modules', modules)