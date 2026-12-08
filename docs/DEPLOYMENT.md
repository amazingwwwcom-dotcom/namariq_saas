# Production Deployment Design

## Existing Bench versus production

The current WSL Bench is useful for app development and review. It should not be treated as a public SaaS production platform. A production design needs supported Linux/container deployment, TLS and DNS, durable database and file storage, monitoring, tested backups, upgrade planning, restricted admin access, and recovery capacity.

## Docker route

The official `frappe_docker` project provides development, demo, and production deployment approaches. Its quick disposable `pwd.yml` setup is not the production path. For a production setup, build a custom versioned image containing Frappe, ERPNext, this control app, and each app that tenant sites are allowed to install. Add app repositories and branch pins to the build configuration; install apps onto sites during site creation. The container stack should remain immutable between releases.

See the official [deployment method guide](https://github.com/frappe/frappe_docker/blob/main/docs/01-getting-started/01-choosing-a-deployment-method.md), [Frappe Docker](https://github.com/frappe/frappe_docker), and [Bench](https://github.com/frappe/bench) documentation. Confirm all app branches align with the same Frappe major version.

## SaaS runtime requirements to decide before automation

1. Hosting provider, region, and data residency
2. Tenant routing: wildcard subdomains, customer domains, DNS automation, and certificate management
3. Shared bench vs isolated bench/container per customer
4. Tenant database and file-store backups, restore SLAs, retention, and encryption
5. Customer site release/app pinning and controlled update windows
6. Resource limits and capacity-based plans
7. Secrets manager and tenant admin invitation/reset process
8. Monitoring, alerting, support access, and audit retention
9. Payment processor, recurring invoice rules, VAT configuration, grace periods, suspension and reactivation policy
10. Offboarding, data export, retention, deletion approval, and legal hold

## Why no inline shell provisioner

ERPNext user-facing requests must not be able to pass arbitrary shell commands, site names, app URLs, or host paths to Bench or Docker. A future orchestrator should accept a narrow job contract with fixed operations and allow-lists, execute asynchronously, be idempotent, and report a signed status/reference back to Frappe. Destructive operations require a second human approval and recoverable backup.
