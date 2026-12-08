# Architecture and Tenant Isolation

## Recommended topology

Use a dedicated control-plane site and a separately managed runtime containing one Frappe site per customer.

```mermaid
flowchart TB
  PlatformStaff --> Control[Control-plane site]
  Control --> Plans[SaaS Plan]
  Control --> TenantRecords[SaaS Tenant]
  Control --> Subs[SaaS Subscription]
  Control --> Ops[SaaS Provisioning Request]
  Ops --> Human[Approved operator / runbook]
  Human --> Hosting[Bench or Docker runtime]
  Hosting --> Tenant1[tenant-a.example.com\nseparate site + database]
  Hosting --> Tenant2[tenant-b.example.com\nseparate site + database]
```

The control app should contain administrative metadata only. It should not query tenant databases, reuse tenant sessions, store tenant Administrator passwords, or expose a general-purpose shell endpoint.

## Tenant isolation choices

- **Separate Frappe site per customer:** recommended for a hosted SaaS where customers must not read one another's data. Sites have separate site configuration and database, though infrastructure and bench code may be shared.
- **Multiple ERPNext Companies in one site:** suitable for trusted companies in one organization with shared administration. It is not equivalent to a customer SaaS tenant boundary; permissions and reports can still be misconfigured.
- **Separate Bench/container per customer:** stronger operational isolation, but costs more to host and maintain. Decide based on threat model, data residency, restore requirements, and service tier.

## Control-plane entities and invariants

1. An ERPNext Customer is the commercial/accounting party.
2. A SaaS Tenant links that Customer to a requested site hostname, plan, contact, release, and time zone.
3. A SaaS Subscription records agreed recurring terms and links to a Customer and Sales Invoice. It does not create invoices or determine VAT.
4. A Provisioning Request is a reviewed intent and audit trail. Its completion reference points to the approved external deployment/change record.
5. No status `Active` should be applied before an active subscription and a completed activation action.
6. Every tenant site is backed up and restored independently under the hosting platform's recovery plan.

## Provisioning request lifecycle

| Status | Responsible role | Meaning |
| --- | --- | --- |
| Draft | SaaS Manager / SaaS Operator | Request is being prepared. |
| Requested | SaaS Manager / SaaS Operator | Sent for manager review. |
| Approved / Rejected | SaaS Manager | Authorized or declined; rejection reason is recorded. |
| In Progress | SaaS Operator | Operator has begun the external runbook. |
| Completed / Failed | SaaS Operator | External reference or failure reason is required. |

The app enforces the state transitions server-side. UI buttons are convenience only; DocType validation and role checks remain authoritative.

## Future provider adapter boundary

If you later automate site creation, do not run `bench new-site` or arbitrary shell commands from a Frappe request handler. Use a separate authenticated provisioning service or deployment controller with:

- allow-listed operation names and release images;
- queue-backed, idempotent jobs with bounded retries;
- scoped service credentials and signed callbacks;
- explicit tenant-to-site mapping and domain validation;
- approval gates for destructive actions;
- secret manager integration rather than tenant passwords in Frappe;
- audit logs, monitoring, backup checks, rollback, and manual recovery procedures.

The current app intentionally defines the workflow and record boundary without claiming that this external execution layer exists.
