import frappe


PLATFORM_ROLES = ("SaaS Manager", "SaaS Operator", "SaaS Billing Manager")


def create_platform_roles():
    """Create the app's narrowly scoped roles idempotently."""
    for role_name in PLATFORM_ROLES:
        if not frappe.db.exists("Role", role_name):
            frappe.get_doc({
                "doctype": "Role",
                "role_name": role_name,
                "desk_access": 1,
                "is_custom": 1,
            }).insert(ignore_permissions=True)
