# Troubleshooting and Release Checks

## Module or DocType is missing

- Confirm the app is installed on the **control-plane site** with `bench --site control.example.com list-apps`.
- Run migrate, rebuild assets, restart workers, and clear site cache if needed.
- Check Error Log and confirm `namariq_saas` is on the Bench apps list.

## Custom roles are missing

Run `bench --site control.example.com migrate`; the app's after-migrate hook creates the roles. Then reload Role Permissions Manager and assign roles to users.

## Cannot approve/start/complete a request

- Check the request's current status and use the next allowed action.
- Check the current user has the SaaS Manager or SaaS Operator role required for that transition.
- Completion requires an external change/deployment reference; failure and rejection require a reason.
- Activation/reactivation needs an Active subscription.
- A second open request for the same tenant and operation is blocked; finish or reject the first one.

## Tenant status did not update

Tenant lifecycle status changes only when an authorized provisioning request reaches an applicable state. Provision Site changes to Provisioning when work starts, then Trial when it completes. Activate, suspend, reactivate, and decommission update status after completion. Backup, restore, and upgrade do not change lifecycle status.

## Release review checklist

- App branch and all dependent app branches target the same Frappe major version.
- Install/migrate/role creation reviewed on disposable staging site.
- DocType schema and permission changes reviewed; no tenant passwords/secrets in fields.
- Provisioning status actions checked for role enforcement and audit trail.
- No runtime path calls `os.system`, `subprocess`, shell, arbitrary URLs, or Docker/Bench commands.
- Backup and restore of control-plane data demonstrated.
- Production image and update procedure versioned; customer data isolation validated separately.
- UAE billing, VAT, privacy, and retention settings reviewed by responsible business/accounting advisers.
