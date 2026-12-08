# Namariq SaaS Control Plane

A Frappe/ERPNext app for managing the **commercial and operational control records** of a hosted ERPNext service. Install it on a dedicated internal control-plane ERPNext site. Customer business data belongs in a separate ERPNext site for each customer.

> **MVP boundary:** This app does not create, delete, upgrade, back up, or suspend real sites. It records and routes approved operational requests; an authorized operator executes them using the hosting platform's runbook and records the external change/ticket reference. There is no cloud provider, Docker, Bench shell, DNS, or payment gateway adapter in this release.

## Architecture

```mermaid
flowchart LR
  User[Platform team] --> Control[Control-plane ERPNext site]
  Control --> Tenant[SaaS Tenant and Subscription records]
  Control --> Request[Approved provisioning request]
  Request --> Operator[Authorized hosting operator]
  Operator --> Runtime[Bench or production Docker platform]
  Runtime --> SiteA[Customer A ERPNext site and database]
  Runtime --> SiteB[Customer B ERPNext site and database]
  SiteA -. isolated tenant data .- SiteB
```

Frappe's site-per-customer model gives each tenant its own site configuration and database. The control-plane site stores tenant metadata and commercial references; it should not store customer ERP records, tenant Administrator passwords, database passwords, or API keys.

## Included records

| DocType | Purpose |
| --- | --- |
| **SaaS Plan** | Plan name/code, billing interval, price, limits, and included app list (informational). |
| **SaaS Tenant** | Customer link, requested hostname, plan, contact, ERPNext release, time zone, and lifecycle status. |
| **SaaS Subscription** | Agreed fee and period, status, next invoice date, and reference to ERPNext Sales Invoice. |
| **SaaS Provisioning Request** | Audited request for provisioning, activation, suspension, backup, restore, upgrade, or decommission. |

Provisioning requests follow a permission-checked lifecycle:

`Draft → Requested → Approved → In Progress → Completed / Failed`

Managers can approve or reject; operators perform and record the external action. A completion reference is required. The tenant's status follows only supported completed requests. Business rules prevent activation/reactivation without an Active subscription, prevent duplicate open operations, and stop direct lifecycle status changes through normal document save.

## Roles created by the app

- **SaaS Manager:** manage plans, tenants, subscriptions, approve/reject requests, and manage the platform records.
- **SaaS Operator:** create/read/update tenant records and execute approved operations; cannot approve them.
- **SaaS Billing Manager:** manage plans and subscriptions and review tenant records.

The install/migrate hook creates these Frappe roles. Assign them only to authorized platform staff. Review DocType permissions after installation and before inviting users.

## Installation

On a separate control-plane Bench/site with ERPNext installed:

```bash
bench get-app https://github.com/amazingwwwcom-dotcom/namariq_saas.git
bench --site control.example.com install-app namariq_saas
bench --site control.example.com migrate
bench build --app namariq_saas
bench restart
```

This app does not replace the deployment stack. For production containers, the app code must be included in a custom image before installing it on the control site or tenant sites. See [Deployment](docs/DEPLOYMENT.md).

## Start-up checklist

1. Use a dedicated control-plane site with HTTPS, backups, restricted login, and named platform users.
2. Assign SaaS roles to the team; do not grant tenant operators Administrator credentials.
3. Create one plan and an ERPNext Customer record for a test tenant.
4. Create a SaaS Tenant and a Pending SaaS Subscription.
5. Create a **Provision Site** request and exercise Request → Approve → Start → Complete using a non-production test site and a real change-ticket reference.
6. Confirm the tenant moves to Trial, then create/activate the subscription using the company's billing approval process.
7. Keep production tenant provisioning manual until a hardened provider adapter, authorization model, recovery plan, and deployment review exist.

## Billing model

The app records subscription terms; it does **not** automatically issue Sales Invoices, collect payment, calculate UAE VAT, suspend service for non-payment, or reconcile gateways. Use ERPNext's normal Sales Invoice and Payment Entry controls, tax templates, and accounting approvals. Link the resulting Sales Invoice reference to the SaaS Subscription and update its status according to your process.

## Documentation

- [Architecture and security model](docs/ARCHITECTURE.md)
- [Installation and roles](docs/INSTALLATION.md)
- [Tenant and subscription operations](docs/OPERATIONS.md)
- [Production deployment approach](docs/DEPLOYMENT.md)
- [Troubleshooting and release checklist](docs/TROUBLESHOOTING.md)

## Compatibility and license

The first release targets Frappe 15 and ERPNext 15; it has not been validated against Frappe 16. Do not install it on a customer's production site without reviewing the permissions and operational runbooks. App code is MIT licensed; ERPNext and Frappe remain separately licensed projects.
