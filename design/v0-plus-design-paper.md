# v0+ design paper

Last updated: 2026-12-30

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

### D1. Where documentation lives

Public design and plans live in this repository (`hyperme-sh/docs`).
Competitive analysis and other private market research live in the private
`hyperme-sh/research` repository and must not be copied into public repos.
Repository-specific implementation docs live in each repository they describe.
The former `hyperme-sh/hypermesh-docs` repository is retired and scheduled for
archive. State each design choice once; other pages link here or to the owning
repository instead of restating it.

### D2. Service call path

Visor, CLI, and IDE clients call Conductor;
Conductor calls Gateway; AIuditor and Host sit behind Gateway. Control-plane
startup, admission, and rollout stay independent of Gateway, AIuditor, Visor,
Conductor, and Host. See [hypermesh-architecture-v0.md](hypermesh-architecture-v0.md)
and [public-bundle/product.md](../public-bundle/product.md).

### D3. Services are containers

Every service is a container, including
services on VMs. Deploy workflows roll images independently of Terraform and
Ansible where infra rules allow.

### D4. Production compute and edge

Production stateless HTTP runs on Azure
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

### D5. VM footprint

Only Edge VMSS, TEST, GitLab, Odoo, and ts-prod may use
VMs, in B v2 (including Arm Bpsv2) or D sizes. This is an architecture limit
to avoid uncontrolled VM sprawl, not a duplicate of infra release rules.

### D6. Gateway

The gateway runs as N stateless replicas behind the edge. No
active/passive VM pair or failover controller. Pause and drain state lives in
plane Postgres. See [inference-gateway.md](../public-bundle/inference-gateway.md).

### D7. Hosts

No internal pause or host hold. Pause and retire are human
control verbs only. Synthetics reserve Fyber hosts through normal renter leases.

### D8. Accounting repo

`controlplane-accounting` lives only in
`hyperme-sh/controlplane-accounting`, split out from controlplane-billing,
plane, and infra.

### D9. Postgres connections: pooling

The owners PostgreSQL server is pooled,
not sized. Production declares the Flexible Server built-in PgBouncer (runtime
port 6432, migrations on 5432) with a default backend pool of 2 per owner;
payment and plane connect directly. TEST Compose runs one plain
`postgres:17.12-alpine` container with database `plane` and no pooler. No
connection reservation, slot B identity, or slot handoff tooling. Remaining
direct SQL connectors should preferably go through **PgBouncer**; some services
still connect directly or are only partly converted (unfinished work).

### D10. Registries

The publisher sends each package to GHCR and the current Azure
Container Registry (`acrfybereus2cg47`). `acrfybercg47`, `acrfyberreleasecg47`,
and other retired registry names are historical only. Historical "ACR only"
notes are not current.

### D11. Runtime ownership and web delivery

Terraform owns durable Azure shells and the
`ignore_changes` runtime fields. Service deploy workflows roll the running image
and runtime settings of existing services. Marketing sites and product frontends
are moving to **Cloudflare Workers** for cost and scale. **s3r.ch is a static
site** (Cloudflare Workers Assets today; see
[FyberLabs/infra s3r.ch assets](https://github.com/FyberLabs/infra/blob/main/docs/features/s3rch-assets.md)).
The **control plane** serves authenticated APIs; the static bundle has no API
routes. Whether websites get a TEST site off `main` or ship semver-tagged
`main` directly to production is **undecided**.

### D12. s3r.ch and Squad sessions

The public s3r.ch client is a static browser app. **Wallet login** and **IdP
login** (Fyber Keycloak or a third-party IdP) are being built to **parity**.
Wallets can support flows that pure PKCE IdP logins do not handle as easily. IdP
users are encouraged to add a wallet, and **binding an IdP account to a wallet
account** is a supported goal. Making secure data handling and signing consistent
across these paths is still an **open challenge**. **Today** the browser session
comes only from **IdP-wrapped PKCE**; Keycloak issues the tokens (see
[s3r.ch oauth-idp](https://github.com/FyberLabs/s3r.ch/blob/master/docs/oauth-idp.md)).
Squad uses the same browser login surface and has no separate session issuer.
auth-service keeps Hypermesh tenant sessions (purposes renter, organization,
network, host_setup) for portal and Hypermesh clients; those sessions do not
replace s3r.ch browser login. **Today** s3r.ch depends on the **sociacl-ids**
package and implements SociACL-style **Check** in browser code without importing
the full SociACL crate. The **direction** is to build s3r.ch heavily on
[SociACL](https://github.com/FyberLabs/SociACL) for forums, grants, and
delegation. Token and artifact signing stay open under D23 and infra cryptography
rules.

### D13. Squad ownership (non-session)

Squad is user-owned. A squad is a
forum owned by a user's key and created from the UI.

### D14. Payments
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

### D15. Fee split

Card processing and the international-card allowance are
bundled into one disclosed platform fee. The Stripe Tax Basic fee is passed in
the platform fee. Connect's $2 monthly plus 0.25% + 25¢ is passed to the host at
payout. Fyber absorbs the 1099 fee. No dispute reserve.

### D16. Platform take (pricing design)

Hosted pricing docs describe hourly
leases (Your Model) with a 12% platform take. Certified per-token quotes in
repository pricing material use 18% in one place and conflicting summaries
elsewhere (`HYPERMESH_TAKE_BPS_P1=1200`, `HYPERMESH_TAKE_BPS_P2=1800`). Platform
take is **pricing design**, not an infra operating rule. Per-token percentages
should be read from live catalog and payment configuration, not from this
paper alone.

### D17. Downtime tolerance

Under one hour of production downtime is
acceptable before v1.

### D18. Orchestrator v1

The orchestrator v1 design gives the orchestrator no
database; Plane owns the only Hypermesh database. See
[orchestrator-v1-agent-routing.md](orchestrator-v1-agent-routing.md). Signing
choices are implementation detail under temporary limits (T6), not a fixed
algorithm.

### D19. Data plane and control plane

The **backend** for hosted products is the **control
plane**: cooperating services above the data plane (for example ACL, API keys,
edge routing, Keycloak, VictoriaMetrics, user and auth services). Those are
**critical** for hyperme.sh and s3r.ch. Services below the data plane (for
example AI, AIuditor, gateway, TURN) can be **optional** depending on the
deployment profile. The **data plane** is centered on
[hyperme-sh/plane](https://github.com/hyperme-sh/plane). Plane owns most internal
service data and several storage kinds behind typed APIs and versioned events.
Delivery boundaries are described in
[delivery-shapes.md](../architecture/delivery-shapes.md).

### D20. Third-party and exceptional services

**Keycloak** is third-party identity
software; Hypermesh does not wrap it in a custom service. **VictoriaMetrics**
(and related telemetry storage) may later need a dedicated SQL host or event bus;
that shape is not fixed today. **AIuditor** is an intentional exception kept
separate from Plane: customer model-assisted request reviews run through the
shared [ai-service](https://github.com/hyperme-sh/ai-service); AIuditor issues
verdicts and keeps review state in its isolated database. Internal prompt
evaluation remains a separate accounting class. Policy, approvals, contracts,
and admission stay on AIuditor with a different security profile than ordinary
control-plane services. See [aiuditor content review](aiuditor-content-review.md) and [ai-service platform inference](ai-service.md).

### D21. Service data access templates

Operators see how each service's data access is configured today in Spanopticon
[profiles/enterprise/service-requirements](https://github.com/hyperme-sh/spanopticon/tree/main/profiles/enterprise/service-requirements).

### D22. Verification persistence

**Intended design:** verification outcomes are recorded
through the data plane PostgreSQL that Plane exposes for verification workflows.
Local KYC client wrappers (for example phone helpers) may keep a SQLite cache on
device; the system of record is Plane-backed SQL. Implementation may still lag
this shape; see the verification service repository and roadmap HM-017.

### D23. Cryptography direction

The long-term target is **P-384** where libraries and
third-party providers allow it. Adoption is still limited, so on-wire **formats
and signing** must stay **upgradeable**, not pinned to one algorithm.

### D24. Spanopticon is deployment integration

Spanopticon is **not** a network-facing
product service. Its **core** is the [control plane](#d19-data-plane-and-control-plane) (see D19). It is the **Compose and Helm deployment and integration** harness
that wires versioned control-plane and optional service containers into a
runnable plane. Its
**release packaging pattern is undecided** (for example a pinned set of service
versions versus `latest` / `latest-v1` channels). Setup should improve through
scripted deployment and the Portal UI. The direction includes regular automated
Compose and Helm runs with full UI test harnesses on lab systems so enterprise
self-host stays approachable.

### D25. TEST integration environment

**TEST** is a live Spanopticon Compose stack on the
**latest semver-tagged** service images. The environment refreshes about every
**fifteen minutes**. **Intended behavior** (not implemented yet): queue container
image updates while integration tests run; locks that block updates must release
reliably so refreshes can proceed. **Today** updates are not held back during
tests. Delivering the intended queuing needs a fresh implementation with careful
lock handling. A forced once-per-day redeploy is only a **possibility under
consideration**.
Integration scenarios and scheduled TEST automation live in
[hyperme-sh/spanopticon](https://github.com/hyperme-sh/spanopticon); see that
repository for what runs today. Individual service or library repositories may
run nightlies that set up fixtures and run checks on their own schedules.
Integration and end-to-end scenarios live in Spanopticon and are scheduled there.

## B. Temporary v0 limits

### T1. Version ceiling

Nothing at or above 0.24 exists in pre-v0 alpha. Stay
below 0.24 until a complete 0.24 can be deployed. 0.24 is an expected safe
semver and a later goal that can be set on all releases together as a beta, not
a frozen line. The product is not beta yet.

### T2. SIWE payout-wallet binding

Auth's SIWE payout-wallet binding,
including payout address and USDC chain id, is cut for now. SIWE sign-in for
s3r.ch stays.

### T3. Gateway history and training databases

No `gateway_history` or
`gateway_training` databases in v0; deferred to v1.

### T4. Private model upload

The partial private model upload implementation
stays as built. No new v0 work on top of it.

### T5. Canary and blue/green

Dropped for now. Not enough traffic, and planning
them sent engineering effort into side quests that blocked releases. Revisit
later.

### T6. s3r.ch session signing

Older design text describes s3r.ch-issued session
tokens (asymmetric EdDSA with a `purpose` claim). The static browser client does
not sign its own sessions; Keycloak issues OIDC tokens today (see D12). Other
signing choices stay open subject to D23. No algorithm is fixed in rules or this
paper.

### T7. TEST expiry (open design point)

TEST keys and fixtures should be
generated automatically with no user interaction. Production genesis or initial
signing is not fully specified yet. Short-lived TEST fixture expiry policies are
not carried forward as standing product rules here.

## C. Not carried forward

- Pre-v1 compatibility bundle rules that blocked ordinary service evolution.
- Per-service databases for each consumer — Plane owns the Hypermesh database.
- Postgres connection sizing and reservation tooling — replaced by pooling (D9).
- Registry publication through a single legacy ACR only — not current (D10).
- Fixed-curve lease ticket or session signing mandates — conflict with
  upgradeable cryptography and open s3r.ch signing (T6).
- Staged promotion with traffic aliases and canary for current release volume —
  dropped for now (T5).
- Frozen historical semver lines kept as active documentation.
- **Draft host payout terms** — product wording exists only as draft; it is
  **not approved** for publication as contractual terms.

For release, deploy, registry, and cryptography constraints, see
[FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md).
