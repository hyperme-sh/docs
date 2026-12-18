# v0+ design paper

Last updated: 2026-12-18

This paper describes **current product and architecture design**. It is written
for customers, integrators, and outside readers. It is **not** a standing agent
or engineering rule set.

Standing operating rules live in
[FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md).
A design determination here can change through an ordinary design decision
without changing a rule. A **temporary v0 limit** is a simplification or scope
cut that lasts until a fuller design exists.

If this paper disagrees with infra `AGENTS.md`, the rule applies for operations;
the conflict should be reported so one side is corrected.

## A. Design determinations (current design)

**D1. Docs home.** Product design source material lived in private
hypermesh-docs. This public docs repository holds the customer-facing slice.
Competitive analysis and other private research belong in a separate private
repository, not here.

**D2. Service call path.** Visor, CLI, and IDE clients call Conductor;
Conductor calls Gateway; AIuditor and Host sit behind Gateway. Control-plane
startup, admission, and rollout stay independent of Gateway, AIuditor, Visor,
Conductor, and Host. See [hypermesh-architecture-v0.md](hypermesh-architecture-v0.md)
and [public-bundle/product.md](../public-bundle/product.md).

**D3. Services are containers.** Every service is a container, including
services on VMs. Deploy workflows roll images independently of Terraform and
Ansible where infra rules allow.

**D4. Production compute and edge.** Production stateless HTTP runs on Azure
Container Apps; public HTTPS goes through Edge HAProxy behind Cloudflare;
L4/UDP runs on the Edge VMSS. Production origin TLS for HTTP applications
terminates on the unified Edge unit's HAProxy. Keycloak on ACA uses
`KC_CACHE=ispn` / `JDBC_PING`. The Edge unit combines HAProxy, coturn, and
gateway on a baseline B2s_v2 plus a 0-to-N D4s VMSS behind a Standard load
balancer. The December 2026 architecture snapshot in
[production-compute-and-edge.md](../architecture/production-compute-and-edge.md)
does not override other documents by declaration alone. From the edge work,
keep the HAProxy TEST edge and the Cloudflare edge; per-service databases /
Option B are not current (Plane owns the database; see D9 and infra rules).

**D5. VM footprint.** Only Edge VMSS, TEST, GitLab, Odoo, and ts-prod may use
VMs, in B v2 (including Arm Bpsv2) or D sizes. This is an architecture limit
to avoid uncontrolled VM sprawl, not a duplicate of infra release rules.

**D6. Gateway.** The gateway runs as N stateless replicas behind the edge. No
active/passive VM pair or failover controller. Pause and drain state lives in
plane Postgres. See [inference-gateway.md](../public-bundle/inference-gateway.md).

**D7. Hosts.** No internal pause or host hold. Pause and retire are human
control verbs only. Synthetics reserve Fyber hosts through normal renter leases.

**D8. Accounting repo.** `controlplane-accounting` lives only in
`hyperme-sh/controlplane-accounting`, split out from controlplane-billing,
plane, and infra.

**D9. Postgres connections: pooling.** The owners PostgreSQL server is pooled,
not sized. Production declares the Flexible Server built-in PgBouncer (runtime
port 6432, migrations on 5432) with a default backend pool of 2 per owner;
payment and plane connect directly. TEST Compose runs one plain
`postgres:17.12-alpine` container with database `plane` and no pooler. No
connection reservation, slot B identity, or slot handoff tooling.

**D10. Registries.** The publisher sends each package to both GHCR and
`acrfybercg47`. `acrfyberreleasecg47` is retired. Historical "ACR only" notes
are not current.

**D11. Runtime ownership.** Terraform owns durable Azure shells and the
`ignore_changes` runtime fields. Service deploy workflows roll the running image
and runtime settings of existing services. TEST s3r.ch is an app container in the
Spanopticon Compose deploy. Production s3r.ch web is declared as a Container App
in `cae-pano-prod-owners`. Cloudflare Workers in front of s3r.ch and test.s3r.ch
serve static public pages and peer routes and forward other requests to the
origin. Hosting for marketing and s3r.ch surfaces is a cost and operations
choice, not fixed to Workers or a single Container App.

**D12. s3r.ch and Squad sessions.** s3r.ch runs its own session issuer inside
the s3r.ch app. Squad uses that same issuer and has no issuer of its own.
auth-service runs a separate unified store for Hypermesh tenant sessions
(purposes renter, organization, network, host_setup). s3r.ch and Squad keep
their sessions; they do not move into auth. Session signing algorithms are not
fixed in this paper (see T6 and infra cryptography rules).

**D13. Squad ownership (non-session).** Squad is user-owned. A squad is a
forum owned by a user's key and created from the UI. The scheduled Squad test
uses fresh sign-ups with no infra harness.

**D14. Payments.**

- Launch USD funds flow: USD card payment through Stripe, Fyber Labs TN LLC
  sells the lease, Stripe handles sales tax and refunds, Stripe Connect pays
  out USD to US bank accounts.
- Hosted payments are fiat-only through Stripe Connect. No Stripe Checkout, and
  no USDC, wallet, or onramp in v0 hosted. Three separate payment systems:
  hosted Connect, internal quota accounting, and a future open crypto SDK.
  Packaged Spanopticon ships fake payments only.
- Connect-only: remove Stripe Checkout and forecast environment variables
  `HYPERMESH_CONNECT_EXPECTED_HOURS_PER_MONTH` and
  `HYPERMESH_CONNECT_EXPECTED_PAYOUTS_PER_MONTH`. Take the actual Connect fee
  from the payout.
- No payout planner. Bank payouts follow the weekly Stripe Connect schedule.
  The $5 payout floor is dropped. Details are in
  [public-bundle/payments.md](../public-bundle/payments.md).

**D15. Fee split.** Card processing and the international-card allowance are
bundled into one disclosed platform fee. The Stripe Tax Basic fee is passed in
the platform fee. Connect's $2 monthly plus 0.25% + 25¢ is passed to the host at
payout. Fyber absorbs the 1099 fee. No dispute reserve.

**D16. Platform take (pricing design).** Hosted pricing docs describe hourly
leases (Your Model) with a 12% platform take. Certified per-token quotes in
repository pricing material use 18% in one place and conflicting summaries
elsewhere (`HYPERMESH_TAKE_BPS_P1=1200`, `HYPERMESH_TAKE_BPS_P2=1800`). Platform
take is **pricing design**, not an infra operating rule. Per-token percentages
should be read from live catalog and payment configuration, not from this
paper alone.

**D17. Downtime tolerance.** Under one hour of production downtime is
acceptable before v1.

**D18. Orchestrator v1.** The orchestrator v1 design gives the orchestrator no
database; Plane owns the only Hypermesh database. See
[orchestrator-v1-agent-routing.md](orchestrator-v1-agent-routing.md). Signing
choices are implementation detail under temporary limits (T6), not a fixed
algorithm.

## B. Temporary v0 limits

**T1. Version ceiling.** Nothing at or above 0.24 exists in pre-v0 alpha. Stay
below 0.24 until a complete 0.24 can be deployed. 0.24 is an expected safe
semver and a later goal that can be set on all releases together as a beta, not
a frozen line. The product is not beta yet.

**T2. SIWE payout-wallet binding.** Auth's SIWE payout-wallet binding,
including payout address and USDC chain id, is cut for now. SIWE sign-in for
s3r.ch stays.

**T3. Gateway history and training databases.** No `gateway_history` or
`gateway_training` databases in v0; deferred to v1.

**T4. Private model upload.** The partial private model upload implementation
stays as built. No new v0 work on top of it.

**T5. Canary and blue/green.** Dropped for now. Not enough traffic, and planning
them sent engineering effort into side quests that blocked releases. Revisit
later.

**T6. s3r.ch session signing.** Older design text describes s3r.ch sessions as
asymmetric (EdDSA) with a `purpose` claim. Current code signs HS256 with
`S3RCH_SESSION_SIGNING_KEY`, with a comment that asymmetric tokens are future
work. Session signing is open: use whatever meets security needs. 256-bit
minimum for now. No algorithm is fixed in rules or this paper.

**T7. TEST expiry (open design point).** TEST keys and fixtures should be
generated automatically with no user interaction. Production genesis or initial
signing is not fully specified yet. INF-024-style hosted-media expiry policy is
not carried forward as a standing rule here.

## C. Not carried forward

- HMD-026 (pre-v1 compatibility bundle) — dropped for INF-040 and INF-041.
- HMD-029, HMD-049 and HMD-055 per-service databases — conflict with Plane
  owning the database.
- HMD-032 sizing — dropped; pooling (D9).
- HMD-033 ACR-only — not current (D10).
- HMD-043 Ed25519-only lease tickets and HMD-052 P-384 — conflict with
  upgradeable cryptography.
- HMD-051 staged promotion with aliases and canary — draft; conflicts with
  current release posture and T5.
- HMD-056 frozen 0.24.x historical record — dropped from active docs;
  historical reference only.
- **HMD-048 draft host payout terms** — product wording draft only. Wording is
  **not approved** for publication as contractual terms; do not treat draft
  host payout copy as approved policy.

## Rule cross-reference (infra only)

Infra rules constrain implementation; they are not copied here. Examples:

| Infra rule topic | Related sections in this paper |
| --- | --- |
| Auto-tag / version posture | T1 |
| Production deploy | T5, D17 |
| Decoupled deploys | D3, D11 |
| TEST Compose | D11 |
| Plane owns the database | D9 |
| PostgreSQL only | D9 |
| Cryptography | T6, D12 |
| Both registries | D10 |