import re

import frappe
from frappe.model.document import Document


HOSTNAME_RE = re.compile(r"(?=^.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")


class SaaSTenant(Document):
    def validate(self):
        self.site_hostname = (self.site_hostname or "").strip().lower().rstrip(".")
        if not HOSTNAME_RE.fullmatch(self.site_hostname):
            frappe.throw("Enter a valid fully qualified hostname, for example tenant.example.com.")
        if self.custom_domain:
            self.custom_domain = self.custom_domain.strip().lower().rstrip(".")
            if not HOSTNAME_RE.fullmatch(self.custom_domain):
                frappe.throw("Customer Domain must be a valid fully qualified hostname.")
        if not frappe.db.exists("Customer", self.customer):
            frappe.throw("Select a valid ERPNext Customer.")
        plan = frappe.get_doc("SaaS Plan", self.plan)
        if not plan.enabled and self.is_new():
            frappe.throw("This SaaS Plan is disabled for new tenants.")

        for field in ("site_hostname", "custom_domain"):
            value = self.get(field)
            if value and frappe.db.exists("SaaS Tenant", {field: value, "name": ["!=", self.name or ""]}):
                frappe.throw(f"{field.replace('_', ' ').title()} is already assigned to another tenant.")

        old = self.get_doc_before_save()
        if old and old.status != self.status:
            frappe.throw("Tenant Status is system-managed; complete an approved Provisioning Request to change it.")
        if old and old.status != "Lead":
            identity_fields = ("customer", "plan", "site_hostname", "custom_domain", "site_version")
            changed = [field for field in identity_fields if old.get(field) != self.get(field)]
            if changed and not frappe.has_role("SaaS Manager"):
                frappe.throw("Only SaaS Manager can change tenant identity or hosting details after setup begins.", frappe.PermissionError)
        if old and old.customer != self.customer and frappe.db.exists("SaaS Subscription", {"tenant": self.name}):
            frappe.throw("Customer cannot be changed after a subscription record exists. Create a reviewed tenant correction instead.")
        if old and old.plan != self.plan and frappe.db.exists("SaaS Subscription", {
            "tenant": self.name,
            "status": ["in", ["Pending", "Trial", "Active", "Past Due", "Suspended"]],
        }):
            frappe.throw("Cancel or expire the current subscription before changing the tenant plan.")
