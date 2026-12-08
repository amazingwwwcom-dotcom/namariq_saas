import re

import frappe
from frappe.model.document import Document
from frappe.utils import flt


class SaaSPlan(Document):
    def validate(self):
        self.plan_code = re.sub(r"\s+", "-", (self.plan_code or "").strip()).upper()
        if not self.plan_code or not re.fullmatch(r"[A-Z0-9][A-Z0-9_-]{1,39}", self.plan_code):
            frappe.throw("Plan Code must use 2–40 letters, numbers, hyphens, or underscores.")
        duplicate = frappe.db.exists("SaaS Plan", {"plan_code": self.plan_code, "name": ["!=", self.name or ""]})
        if duplicate:
            frappe.throw(f"Plan Code {self.plan_code} is already in use.")
        if flt(self.recurring_fee) < 0:
            frappe.throw("Recurring fee cannot be negative.")
        if int(self.max_users or 0) < 1 or int(self.max_storage_gb or 0) < 1:
            frappe.throw("Maximum users and storage must each be at least 1.")
