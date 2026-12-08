import frappe
from frappe.model.document import Document


TRANSITIONS = {
    "request": ("Draft", "Requested", {"SaaS Manager", "SaaS Operator"}),
    "approve": ("Requested", "Approved", {"SaaS Manager"}),
    "reject": ("Requested", "Rejected", {"SaaS Manager"}),
    "start": ("Approved", "In Progress", {"SaaS Operator"}),
    "complete": ("In Progress", "Completed", {"SaaS Operator"}),
    "fail": ("In Progress", "Failed", {"SaaS Operator"}),
    "cancel": ("Draft", "Cancelled", {"SaaS Manager", "SaaS Operator"}),
}


class SaaSProvisioningRequest(Document):
    def validate(self):
        tenant = frappe.get_doc("SaaS Tenant", self.tenant)
        old = self.get_doc_before_save()
        if not old and self.status != "Draft":
            frappe.throw("New provisioning requests must start in Draft status.")
        if old and not self.flags.get("allow_audit_update"):
            audit_fields = ("requested_by", "requested_on", "approved_by", "approved_on", "executed_by", "started_on", "completed_on")
            if any(old.get(field) != self.get(field) for field in audit_fields):
                frappe.throw("Request audit fields can only be set by the controlled status actions.")
        if old and (old.tenant != self.tenant or old.operation != self.operation):
            frappe.throw("Tenant and operation are locked after a provisioning request is created.")
        if old and old.status in {"Completed", "Failed", "Rejected", "Cancelled"}:
            if old.completion_reference != self.completion_reference or old.failure_reason != self.failure_reason:
                frappe.throw("Outcome evidence is locked after a request reaches a final status.")
        if not old:
            allowed_states = {
                "Provision Site": {"Lead", "Failed"},
                "Activate Site": {"Trial"},
                "Suspend Site": {"Active", "Trial"},
                "Reactivate Site": {"Suspended"},
                "Backup Site": {"Trial", "Active", "Suspended"},
                "Restore Site": {"Trial", "Active", "Suspended"},
                "Upgrade Site": {"Trial", "Active"},
                "Decommission Site": {"Trial", "Active", "Suspended", "Failed"},
            }
            if tenant.status not in allowed_states.get(self.operation, set()):
                frappe.throw(f"{self.operation} is not available while tenant status is {tenant.status}.")
            open_request = frappe.db.exists("SaaS Provisioning Request", {
                "tenant": self.tenant,
                "operation": self.operation,
                "status": ["in", ["Draft", "Requested", "Approved", "In Progress"]],
            })
            if open_request:
                frappe.throw(f"An open {self.operation} request already exists for this tenant: {open_request}.")
        if self.operation in {"Activate Site", "Reactivate Site"}:
            active = frappe.db.exists("SaaS Subscription", {"tenant": tenant.name, "status": "Active"})
            if not active:
                frappe.throw("Activation requires an Active SaaS Subscription.")
        if self.status == "Completed" and not self.completion_reference:
            frappe.throw("Record the external deployment/ticket reference before completing this request.")
        if self.status == "Failed" and not self.failure_reason:
            frappe.throw("Enter the failure reason before marking the request Failed.")
        if self.status == "Rejected" and not self.failure_reason:
            frappe.throw("Enter a rejection reason before rejecting the request.")

        if old and old.status != self.status:
            action = next((key for key, (_, target, _) in TRANSITIONS.items() if target == self.status), None)
            if not action or old.status != TRANSITIONS[action][0]:
                frappe.throw(f"Invalid provisioning request status change: {old.status} to {self.status}.")
            allowed_roles = TRANSITIONS[action][2]
            if not any(frappe.has_role(role) for role in allowed_roles):
                frappe.throw("Your role is not allowed to make this provisioning status change.", frappe.PermissionError)

    def on_update(self):
        old = self.get_doc_before_save()
        if old and old.status == self.status:
            return
        tenant_status = None
        if self.operation == "Provision Site" and self.status == "In Progress":
            tenant_status = "Provisioning"
        elif self.operation == "Provision Site" and self.status == "Failed":
            tenant_status = "Failed"
        elif self.status == "Completed":
            tenant_status = {
                "Provision Site": "Trial",
                "Activate Site": "Active",
                "Suspend Site": "Suspended",
                "Reactivate Site": "Active",
                "Decommission Site": "Closed",
            }.get(self.operation)
        if tenant_status:
            frappe.db.set_value("SaaS Tenant", self.tenant, "status", tenant_status, update_modified=True)


@frappe.whitelist()
def transition(name, action, completion_reference=None, failure_reason=None):
    if action not in TRANSITIONS:
        frappe.throw("Unknown provisioning request action.")
    doc = frappe.get_doc("SaaS Provisioning Request", name)
    doc.check_permission("write")
    source, target, roles = TRANSITIONS[action]
    if doc.status != source:
        frappe.throw(f"This request is {doc.status}; action {action} requires status {source}.")
    if not any(frappe.has_role(role) for role in roles):
        frappe.throw("Your role is not allowed to perform this action.", frappe.PermissionError)
    if action == "approve" and doc.requested_by == frappe.session.user:
        frappe.throw("A SaaS Manager cannot approve their own provisioning request.")
    if action == "start" and doc.approved_by == frappe.session.user:
        frappe.throw("The approver cannot execute the same provisioning request.")
    if action == "complete":
        doc.completion_reference = completion_reference
        doc.executed_by = frappe.session.user
        doc.completed_on = frappe.utils.now_datetime()
    if action in {"fail", "reject"}:
        doc.failure_reason = failure_reason
    if action == "fail":
        doc.executed_by = frappe.session.user
    if action == "start":
        doc.executed_by = frappe.session.user
        doc.started_on = frappe.utils.now_datetime()
    if action == "approve":
        doc.approved_by = frappe.session.user
        doc.approved_on = frappe.utils.now_datetime()
    if action == "request":
        doc.requested_by = frappe.session.user
        doc.requested_on = frappe.utils.now_datetime()
    doc.status = target
    doc.flags.allow_audit_update = True
    doc.save()
    return {"status": doc.status, "name": doc.name}
