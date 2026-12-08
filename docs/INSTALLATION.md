# Installation

## Prerequisites

- A dedicated Frappe/ERPNext 15 control-plane site.
- A separate, reviewed hosting runtime for customer sites. The user's current WSL development bench is not a hardened production SaaS environment.
- Backups and restore procedures tested for the control site.
- A platform owner, SaaS Manager, operator, and billing approver.

## Install in a Bench environment

Back up the control site first:

```bash
bench --site control.example.com backup --with-files
```

Then install and migrate:

```bash
bench get-app https://github.com/amazingwwwcom-dotcom/namariq_saas.git
bench --site control.example.com install-app namariq_saas
bench --site control.example.com migrate
bench build --app namariq_saas
bench restart
```

Verify `namariq_saas` in `bench --site control.example.com list-apps`, then find the **Namariq SaaS** module and its DocTypes using Awesome Bar search.

## Roles and permissions

The app creates roles during install/migrate:

1. Assign **SaaS Manager** to the platform owner(s).
2. Assign **SaaS Operator** to staff who execute hosting runbooks.
3. Assign **SaaS Billing Manager** to staff who manage plans/subscriptions.
4. Keep System Manager access limited; it can bypass normal operational role boundaries.
5. Review each DocType's Role Permissions Manager before production use.

User permission scoping by tenant is not a customer self-service feature in this MVP. Do not expose the control site directly to tenant customers.

## Upgrade

Back up first. Update the app checkout according to your deployment process, then run `bench --site control.example.com migrate`, rebuild assets, and restart the production stack. For Docker, build and deploy a versioned image containing the new app code; do not edit running containers.

## Uninstall

This is an operational control app. Before uninstalling, export tenant and subscription registers, close or migrate open provisioning requests, and take a backup. Uninstalling the app does not uninstall or remove customer sites. Follow supported Bench uninstall steps for the installed Frappe version and review DocType deletion behavior first.
