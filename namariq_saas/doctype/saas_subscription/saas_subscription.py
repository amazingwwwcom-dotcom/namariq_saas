import frappe
from frappe.model.document import Document
from frappe.utils import flt, getdate


class SaaSSubscription(Document):
    def validate(self):
        tenant = frappe.get_doc("SaaS Tenant", self.tenant)
        plan = frappe.get_doc("SaaS Plan", tenant.plan)
        old = self.get_doc_before_save()
        if old and old.tenant != self.tenant:
            frappe.throw("Subscription cannot be reassigned to another tenant.")
        if self.is_new():
            self.customer = tenant.customer
            self.plan = plan.name
            self.billing_interval = plan.billing_interval
            if not self.billing_amount:
                self.billing_amount = plan.recurring_fee
            if not self.currency:
                self.currency = plan.currency
        if self.customer != tenant.customer:
            frappe.throw("Subscription Customer must match the linked tenant's ERPNext Customer.")
        if flt(self.billing_amount) < 0:
            frappe.throw("Agreed billing amount cannot be negative.")
        if self.end_date and getdate(self.end_date) < getdate(self.start_date):
            frappe.throw("Subscription end date cannot be earlier than its start date.")
        if self.last_sales_invoice:
            invoice_customer = frappe.db.get_value("Sales Invoice", self.last_sales_invoice, "customer")
            if invoice_customer != self.customer:
                frappe.throw("The linked Sales Invoice must belong to the subscription Customer.")

        if not old and self.status != "Pending":
            frappe.throw("New subscriptions must start in Pending status.")
        if not old and frappe.db.exists("SaaS Subscription", {
            "tenant": self.tenant,
            "status": ["in", ["Pending", "Trial", "Active", "Past Due", "Suspended"]],
        }):
            frappe.throw("This tenant already has an open subscription. Update its existing record instead.")
        if old and old.status != self.status:
            if not (frappe.has_role("SaaS Billing Manager") or frappe.has_role("SaaS Manager")):
                frappe.throw("Only SaaS Billing Manager or SaaS Manager can change subscription status.", frappe.PermissionError)
            allowed = {
                "Pending": {"Trial", "Active", "Cancelled"},
                "Trial": {"Active", "Past Due", "Cancelled", "Expired"},
                "Active": {"Past Due", "Suspended", "Cancelled", "Expired"},
                "Past Due": {"Active", "Suspended", "Cancelled", "Expired"},
                "Suspended": {"Active", "Cancelled", "Expired"},
            }
            if self.status not in allowed.get(old.status, set()):
                frappe.throw(f"Subscription cannot move from {old.status} to {self.status}.")
