# Terraform owns durable Azure infrastructure and service workflows own runtime revisions

Recorded December 2, 2026. Internal.

This decision clarifies rules 2 and 8 of the
[November 27 deploy-model lock](2026-11-27-v0-design-locks.md#deploy-model).

1. **Terraform owns durable Azure infrastructure.** FyberLabs/infra declares
   Container App and App Service shells, Key Vault, identities and RBAC,
   networking, DNS, and storage. Rule 8 governs creation, changes, and
   deletion of those resources. Secret values stay in Key Vault under the
   existing custody rules. Applications receive references through their
   assigned identities.
2. **Service deploy workflows own routine runtime revisions.** They select
   the running image and apply runtime app settings on the existing service.
   On Azure, the workflow uses a scoped Container App update or App Service
   settings update. On VMs, the service deploy workflow updates the runtime
   through its Compose or Ansible delivery path. TEST follows the moving
   channel. A runtime change alone never runs or waits for Terraform or an
   unrelated production check. Production follows its existing promotion
   authority.
3. **Terraform ignores service-owned runtime fields on existing shells.**
   Use `ignore_changes` for the Container App's running image and environment
   and the App Service's running image and app settings. Keep infrastructure
   fields under Terraform. If the provider requires bootstrap values at
   creation, the service deploy workflow takes ownership of subsequent
   revisions. Cover the boundary in CI with a drift-only no-change plan or a
   contract check.

Start with s3r.ch TEST web and peer. The other TEST Container Apps and the
production shells follow through their owning rollout paths.
[Implementation tracker](https://github.com/FyberLabs/infra/issues/4052) ·
[Decision issue](https://github.com/hyperme-sh/hypermesh-docs/issues/610)
