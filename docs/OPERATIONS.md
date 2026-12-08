# Tenant and Subscription Operations

## Create a tenant

1. In ERPNext, create or confirm the **Customer** for the contracting/billing entity.
2. Create a **SaaS Plan** with an enabled flag, price/currency, billing interval, and documented limits.
3. Create a **SaaS Tenant**; select the Customer and plan, enter a requested fully qualified hostname, tenant administrator contact, ERPNext release, and time zone.
4. Create a **SaaS Subscription** in Pending status. Record the agreed fee, billing interval, effective dates, and next invoice date.
5. Raise a **SaaS Provisioning Request** with operation **Provision Site** and explain the request.
6. Select **Request Approval**. A SaaS Manager reviews hostname, plan, support scope, data region, and commercial approval, then Approves or Rejects with a reason.
7. After approval, a SaaS Operator selects **Start Work** and follows the approved hosting runbook outside the control site.
8. When the actual tenant site has been provisioned and verified, select **Complete** and enter a deployment/change-ticket reference. The control record then marks the tenant Trial.
9. Use ERPNext Sales Invoice and Payment Entry according to the accounting process. Link the Sales Invoice to the subscription and change subscription status only after commercial approval/payment terms are met.

The `Complete` button records operator attestation and a reference; it does not execute or verify site creation by itself.

## Activate, suspend, restore, or close

1. Create a new Provisioning Request against the tenant with the required operation.
2. SaaS Manager approval is required.
3. SaaS Operator performs the external runbook and records a deployment/change reference or failure reason.
4. Completion updates the SaaS Tenant status for provision, activate, suspend, reactivate, or decommission operations.

Activation/reactivation requires an Active SaaS Subscription. Backup, restore, upgrade, and decommission must follow separately approved operational policies. Decommission should include data export, retention/legal hold review, customer notice, backup decision, and an explicit destructive-action approval before the host operator acts.

## Subscription and finance workflow

- SaaS Subscription is a commercial tracking record, not an accounting ledger.
- Create the customer Sales Invoice using the correct company, items, income account, tax template, and UAE VAT treatment.
- Submit invoices through ERPNext's normal approval process, then record receipts via Payment Entry.
- Link the Sales Invoice reference in the SaaS Subscription and update status with the billing approver's evidence.
- Handle credit notes, refunds, annual proration, VAT changes, and payment gateways through approved accounting configuration; this app does not calculate them.
- Do not automatically suspend a tenant solely based on an overdue field until contractual notice, grace period, customer support, and data-access policy are approved.

## Handover checklist for each tenant

- Contract/customer authorization recorded
- Plan and limits confirmed
- Tenant hostname and DNS owner confirmed
- Release/apps and data region agreed
- Backup/retention and restore objective recorded
- Tenant admin identity handed over through a secure invitation/reset flow
- HTTPS and domain routing tested
- Separate site/database confirmed
- HR/accounting access controls reviewed
- Deployment reference saved in request
- Subscription invoice/collection reference reconciled
