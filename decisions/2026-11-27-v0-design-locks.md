# v0 design locks from the 2026-11-27 drift audit

Recorded November 27, 2026. Internal. Status: locked.

These decisions settle the design questions raised by the November 27 drift
audit of gateway, auth, payment, plane and their deployment. They are locks,
not proposals. Where another page disagrees, this page wins and the other page
is wrong. A change to any lock needs a new dated decision in this folder that
the owner approves.

Implementation is tracked per owning repository in the
[v0 design drift tracker](https://github.com/hyperme-sh/hypermesh-docs/issues/588). Each cut issue names the files to
change and its done criteria.

## Deploy model

These rules apply to every service and every environment.

The [December 2 runtime deployment decision](2026-12-02-runtime-deployment-ownership.md)
clarifies ownership of runtime app settings under rules 2 and 8.

1. **Every service is a container.** That includes services that run on VMs.
2. **Container deploys are decoupled from Terraform and Ansible.** Deploying a
   new service version never runs, waits on or requires a Terraform apply or an
   Ansible run, and a Terraform apply or Ansible run never deploys a service
   version. Terraform declares the resources a container runs on. It does not
   select or roll out images.
3. **Infrastructure ships first and is harmless to current prod.** When a
   release needs a Terraform or Ansible change, that change merges and applies
   before the release, in a form the running production version tolerates.
   Matching TEST to an older state is not required. There are no
   chicken-and-egg deploys, where a container needs infrastructure that only
   exists after the container is deployed.
4. **No undocumented state, fixtures, interfaces or rollout requirements.** A
   deploy may only depend on what the design docs describe. A TEST release
   exercises exactly what production will need, so nothing appears for the
   first time on a production deploy attempt. New rollout prerequisites, peer
   bindings, seeded records or cross-service ordering need a design decision
   first.
5. **Nightly and batch work runs from the cron-based runner on the VPN.** Jobs
   run at their scheduled time on that runner, not on ad-hoc hosts.
6. **The Compose lock does not block container updates.** A workflow or batch
   job may hold the deployment lock only while it changes the deployment. It
   must not hold it for the duration of a test run, so container updates
   proceed between workflow runs.
7. **Images are selected by version or minor tag.** No digest pinning. A digest
   may be recorded to verify what a tag resolved to. It never selects what
   runs.
8. **All cloud resources live in Terraform in FyberLabs/infra.** No resources
   are created, changed or deleted by scripts, the CLI, the portal or REST
   calls. Deploy scripts do not create resources, write Key Vault secret
   values, or run `terraform import`, `untaint` or `force-unlock`.
9. **Every PR carries its docs update.** A PR that changes behavior, an
   interface, a dependency or a rollout step updates the affected page in this
   repository, or in the service's own docs, in the same PR. Decisions live in
   docs, not only in issue threads.

<a id="pre-v1-migration-rule"></a>

## Pre-v1 compatibility rule

Updated with decision 16.

- Compatibility is checked and signed off as part of the plan, before a tag is
  cut. Deployment and rollout never check compatibility.
- Before v1, a minor tag, the default from v0 on, may break compatibility of
  any kind. There are no compatibility windows, overlap periods, legacy modes,
  dual-read or dual-write paths, expand/contract sequencing or schema-downgrade
  rollback.
- A patch and compatibility policy is phased in after the official v0 release,
  not before.
- A release with schema changes rolls forward only. It skips the side-by-side
  canary. A service applies its own schema when it starts.
- Production downtime under one hour is acceptable before v1.

This rule wins where another page or a repository guide, including the patch
compatibility line in `AGENTS.md`, asks for compatibility before v1.

## Decisions

### 1. Payments are fiat only

Updated 2026-11-30 by the
[Connect-only decision](2026-11-30-connect-only-payments.md).

This lock covers Fyber's hosted network. Hosted payments use Stripe Connect
only. Renters pay in USD by credit card through Stripe Connect's card payment
flow, and hosts are paid in USD through Connect transfers and weekly Connect
payouts. A host may choose to skip a payout or take it later. There is no
other schedule and no minimum. There is no Stripe Checkout anywhere: no
Checkout Session, no Checkout automatic tax and no Checkout setup step.
Fyber Labs TN LLC sells the lease. Sales tax is
calculated with the standalone Stripe Tax API from a billing-address snapshot
that payment-service stores before payment, in every US state where the law
requires collection. Connect fees are passed to the host at payout and taken
from the payout itself; there is no monthly hours or
payout-count estimate. v0 has no stablecoin,
USDC, wallet, onramp or Base payout rail on the hosted network. Cut the `/usdc`
and `/wallet` lease payment routes, the stablecoin Checkout and onramp routes,
the Base payout proofs and the crypto dependencies (`solders`, `eth-abi`,
`eth-utils`) from the hosted services. Earlier pages that call wallet-funded
USDC retained in v0 are superseded.

There are three separate payment systems:

1. Fyber's hosted payments: Stripe Connect only. USDC on the hosted network is
   planned later work, needs its own design before code, and stays on Connect.
2. Internal token accounting for enterprise and self-hosted installs: the
   `internal` backend of controlplane-accounting, with quota units that are not
   money ([accounting isolation](../design/accounting-isolation.md)).
3. A crypto SDK for other networks that want to launch their own token or serve
   countries Fyber does not support. It is planned, open, and kept out of the
   hosted services and the base self-hosted bundle. The controlplane-sdk wallet,
   USDC and SIWE APIs belong to it and are not cut by this lock.

Packaged and self-hosted Spanopticon ships only a bundled fake payment system,
with no Stripe, Connect or Checkout path and no real money. Payment
verification for packaged installs comes later and needs its own design.

### 2. PostgreSQL only

No Redis anywhere, including SIWE challenges. Each service keeps its state in
its own PostgreSQL database. No local SQLite stores for durable state.

### 3. No SIWE payout-wallet binding

Auth's SIWE payout-wallet binding is cut, including the payout address and
USDC chain id. SIWE sign-in for s3r.ch stays.

### 4. One session store

auth-service runs one unified session store that issues tenant-session JWTs
with a `purpose` claim (for example renter or host setup). The separate
scoped, network, connect, pairing and first-link session types fold into it or
are removed. s3r.ch and Squad keep s3r.ch's own session manager
([decision 17](#17-squad-is-user-owned)).

### 5. Postgres connections are sized, not reserved

The owners PostgreSQL server is sized for every service's fixed connection
pool, or a pooler is added in front of it. Each service uses a fixed pool.
There is no connection reservation, slot B identity or slot handoff during a
rollout, and that tooling is deleted.

### 6. One registry

`acrfybercg47` is the only container registry. Services deploy from it. A
GHCR-to-ACR mirror is not a deploy source. `acrfyberreleasecg47` is gone and
nothing references it.

### 7. Gateway is N stateless replicas

The gateway runs as N stateless replicas behind the edge. There is no
active/passive VM pair and no failover controller. Pause and drain state lives
in plane PostgreSQL, so every replica sees the same state. The gateway keeps no
durable local state.

### 8. No gateway history or training databases in v0

Saved chat history and training-data databases are not built or deployed until
v1. The `gateway_history` and `gateway_training` production databases and their
code paths are removed.

### 9. No internal pause or hold

There is no host hold action and no internal pause.

- `pause` and `retire` are human control verbs only. Only a person acting
  through an authenticated owner, leaser or operator request sets them. On the
  host fleet they belong to the host's bound owner or an operator. A leaser's
  request is scoped to the leaser's own lease (stop or cancel it) and cannot
  take another owner's host out of service.
- Nothing internal stops a host from making money if it can. The system does
  not own or select any host state except clear error states.
- Gateway, plane and watchdog may diagnose a clear error state, such as a
  failed health check or an unreachable tunnel. Diagnosing an error is not a
  pause.
- Synthetics and tests in TEST and production reserve Fyber-owned hosts the way
  a renter does, through the normal lease path. They do not pause, hold or lock
  a host.

Plane's host-fleet `pause` action from plane #340 is not renamed to `hold`. It
is removed, or kept only as the human pause verb. Infra's
`sell_state = 'paused'` candidate predicate from infra #3841 and its runbook
language are removed.

### 10. Private model uploads stay as built

The partial private model upload implementation stays. No new work is required
for v0.

### 11. controlplane-accounting has one home

`controlplane-accounting` lives only in its standalone repository,
[hyperme-sh/controlplane-accounting](https://github.com/hyperme-sh/controlplane-accounting).
The copies in controlplane-billing, plane and infra are deleted, and consumers
depend on the standalone package.

### 12. No payment payout planner

payment-service does not plan, batch or dispatch bank payouts. Bank payouts
follow the Stripe Connect payout schedule on the connected account, set to
weekly. The bank plan, holiday calendar and bank approval code is removed.

The $5 payout floor is dropped. Stripe has no minimum payout amount setting for
automatic payouts, and its minimum balance feature holds an amount back rather
than waiting for it to build up. Payouts are weekly. A host may choose to skip
a payout or take it later. There is no other schedule and no minimum
([fiat flow, no $5 payout floor](../design/payments-connect-fiat.md#no-5-payout-floor)).

### 13. Keep and fix the canary system

The existing canary system stays and is fixed. Its failures come from
PostgreSQL connection reservations and from undocumented dependencies and
fixtures that fail a rollout. Fixes remove those, per decision 5 and the deploy
model. Canary docs stay. Only migration and backward-compatibility language
that conflicts with the pre-v1 compatibility rule is struck. A release with schema changes skips the canary
and rolls forward only (decision 16).

### 14. One production origin TLS terminator

Superseded for Fyber production compute topology by the
[2026-12-10 production architecture](2026-12-10-production-architecture.md).
Production origin TLS for `auth.hyperme.sh`, `portal.hyperme.sh`,
`gateway.hyperme.sh`, and related API paths now terminates on the unified Edge
scaling unit HAProxy behind Cloudflare. Owner HTTP services sit on internal ACA
in `cae-pano-prod-owners`.
Cloudflare remains the public edge.

Recorded 2026-11-27 (historical): the `keycloak-edge` HAProxy VM was the single
production origin TLS terminator behind Cloudflare, for `auth.hyperme.sh`,
`gateway.hyperme.sh` and the API origin. The VM accepted Cloudflare only. The
`gateway.hyperme.sh` DNS record is declared in Terraform.

### 15. Fees and pricing

Recorded 2026-11-27. Details, rules and sources are in
[fiat payments and fees](../design/payments-connect-fiat.md#pricing-decisions-2026-11-27).

1. Card processing is not shown as a separate card-fee line. Card network
   rules allow a credit card surcharge only on credit cards, within 3% and cost,
   at one rate for every card of a brand, and not in every state. It is bundled
   into one disclosed
   platform fee on every lease charge, shown with the all-in total.
2. The 1.5% international-card fee is not charged only to non-US cards, because
   a surcharge cannot vary by issuer. It is folded into the platform fee as an
   allowance set from the measured non-US card share (`card.country`).
3. Stripe Tax uses the standalone Tax API (Tax Basic). Its fee is passed to the
   renter in the platform fee; sales tax is its own line.
4. Connect's $2 active-account fee and 0.25% + 25¢ payout fee are passed to
   the host at payout and taken from the payout itself. They are listed as
   separate lines if Stripe allows; otherwise they are bundled into Fyber's
   own flat fee plus percentage
   ([Connect-only decision](2026-11-30-connect-only-payments.md)).
   A payout is sent only when the host's available balance covers that fee
   and Stripe's own minimum payout amount. Fyber absorbs only the 1099
   processing fee.
5. Fyber pays 1099 filing fees for now; they are decoupled from payouts.
6. No reserve for disputes or kept refund fees for now. A renter dispute fee is
   not adopted, because no Stripe or card network rule found allows it.
   The collusion and dispute exposure this leaves is recorded as a known risk to
   revisit before live Connect transfers are turned on.
7. Weekly payouts are accepted even for small balances.

### 16. Release and compatibility

Recorded 2026-11-27.

- **Tags only.** A release is a tag. TEST runs the v0 latest tag of each
  service, and production promotes tags. A rollout pulls the tag. A digest only
  records what a tag resolved to.
- **Compatibility is part of the plan.** It is checked and signed off before the
  tag is cut, never at deployment or rollout.
- **Minor tags may break.** Before v1, a minor tag, the default from v0 on, may
  break compatibility of any kind. Patch and compatibility policy is phased in
  after the official v0 release.
- **Schema changes roll forward.** A release with schema changes skips the
  side-by-side canary and rolls forward only. Releases without schema changes
  keep the canary (decision 13). This removes the shared-database problem of
  two colors on one schema.
- **Downtime.** Before v1, production downtime under one hour is acceptable.
- **No HMAC in container or release signing.** HMAC is not used for container,
  image or release signing and verification, or for promotion. Lease tickets
  are Ed25519 only, with no overlap period. Signing containers or releases with
  a shared key tends to lead to digest pinning, which the design locks rule out.
  Other HMAC uses are allowed, for example the pricing lottery seed, AIuditor
  program signatures, crash registration grants and private-model upload
  tokens. Code removal of the signing uses is tracked on the owning
  repositories' v0 issues.

### 17. Squad is user-owned

Recorded 2026-11-27. Details are in the
[Squad design](../design/squad-agent-workers.md).

1. **s3r.ch keeps its own session manager.** It signs sessions with an
   asymmetric key instead of HS256 and the global `IDENTITY_SESSION_SECRET`.
   The subject is the SEA public key and every token carries a `purpose`
   claim. Media signing uses its own key. Squad runs no session issuer of its
   own.
2. **Plane trusts the owner's delegation.** Plane accepts the squad owner's
   SEA-signed delegation, checked through ACL, only for bots, leases, tenant
   and payer that belong to the Hypermesh account the owner linked by signing
   a Plane-issued challenge. The per-forum `hm_fop_` and `hm_fcm_` credentials
   and the Plane roster copied into the site are dropped.
3. **Squads are created by users.** A squad is a forum owned by a user's SEA
   key and created from the UI. Only named infrastructure secrets exist, each
   declared in Terraform. There are no per-squad keys, seeded identities or
   rosters.
4. **Tests sign up real users.** The scheduled Squad test covers s3r.ch and a
   local Visor agent. Each run signs up new users through the documented flow
   and creates its own squad. Nothing is seeded. There is no infra-owned
   harness, no infra setup or teardown, and no new s3r.ch delete routes for
   tests. The model-lease path stays in Hypermesh's own suite.
5. **No run gate.** The Portal and Auth run-bound browser admission code is
   deleted. [controlplane-portal#266](https://github.com/hyperme-sh/controlplane-portal/issues/266)
   and [auth-service#111](https://github.com/hyperme-sh/auth-service/issues/111)
   are closed as not planned.
6. **Pilot data is deleted.** All Squad pilot data, Blob containers and seeded
   keys in TEST and production are deleted with no migration. Azure resources
   are removed only through Terraform in FyberLabs/infra.

## Pages updated with this decision

- [Architecture v0](../design/hypermesh-architecture-v0.md)
- [Delivery roadmap](../versioned-roadmap.md) and [roadmap.md](../roadmap.md)
- [Payments](../payments.md), [public payments](../public-bundle/payments.md),
  [accounting isolation](../design/accounting-isolation.md) and the superseded
  [USDC onramp](../design/payments-usdc-onramp.md),
  [USDC providers](../design/usdc-provider-alternatives.md) and
  [wallet status](../design/wallet-payment-accounting-status.md) pages
- [Inference gateway](../public-bundle/inference-gateway.md) and
  [deployment scenarios](../public-bundle/deployment-scenarios.md)
- [Fleet management](../design/fleet-management.md) and
  [hosts](../public-bundle/hosts.md)
- [Staged production promotion and canary](../deployment/staged-prod-promotion.md),
  [production infra roadmap](../prod-infra-buildout-roadmap-2026-11-05.md) and
  [Ansible deployment architecture](../deployment/ansible-architecture.md)
- [Fiat payments through Stripe Connect](../design/payments-connect-fiat.md)
  (new), with the payout floor change carried into the product, roadmap,
  pricing, investor and counsel question pages
- Decision 15 fees and pricing: [payments pricing math](../payments.md#approved-pricing-math),
  [public payments](../public-bundle/payments.md#take-and-quotes) and the
  [pricing memo](../pricing-floor-and-bidding-2026-09-25.md)
- Decision 16 release and compatibility: [staged production promotion and canary](../deployment/staged-prod-promotion.md),
  [delivery roadmap](../versioned-roadmap.md),
  [deployment scenarios](../public-bundle/deployment-scenarios.md), the ticket
  rows in the [architecture record](../design/hypermesh-architecture-v0.md) and
  the lottery derivation in the [pricing memo](../pricing-floor-and-bidding-2026-09-25.md)
- Decision 17 Squad: [Squad design](../design/squad-agent-workers.md),
  [architecture v0](../design/hypermesh-architecture-v0.md) pilot storage rows
  and the [roadmap](../versioned-roadmap.md#v1-vertical-slices) summary

## Cut issues

- [hyperme-sh/gateway#109](https://github.com/hyperme-sh/gateway/issues/109): decisions 2, 6, 7, 8, 16 and the deploy model
- [hyperme-sh/auth-service#112](https://github.com/hyperme-sh/auth-service/issues/112): decisions 2, 3, 4, 13 and 16
- [hyperme-sh/payment-service#217](https://github.com/hyperme-sh/payment-service/issues/217): decisions 1, 2, 11, 12 and 13
- [hyperme-sh/plane#346](https://github.com/hyperme-sh/plane/issues/346): decisions 7, 9, 10, 11 and 16
- [FyberLabs/infra#3859](https://github.com/FyberLabs/infra/issues/3859): decisions 5, 6, 7, 8, 9, 11, 13, 14, 16 and the deploy model
- [hyperme-sh/controlplane-identity#44](https://github.com/hyperme-sh/controlplane-identity/issues/44): the pre-v1 compatibility rule, decision 16 and the deploy model
- [hyperme-sh/payments-access#45](https://github.com/hyperme-sh/payments-access/issues/45): decision 11 and the deploy model
- [hyperme-sh/controlplane-billing#47](https://github.com/hyperme-sh/controlplane-billing/issues/47): decision 11
- [hyperme-sh/payment-service#218](https://github.com/hyperme-sh/payment-service/issues/218): decision 15 platform fee and host-side Connect fee deduction
- Decision 16 HMAC removal from container, release and ticket signing: [hyperme-sh/ticket#36](https://github.com/hyperme-sh/ticket/issues/36),
  [hyperme-sh/spanopticon#119](https://github.com/hyperme-sh/spanopticon/issues/119),
  [hyperme-sh/aiuditor#117](https://github.com/hyperme-sh/aiuditor/issues/117),
  [hyperme-sh/controlplane-portal#267](https://github.com/hyperme-sh/controlplane-portal/issues/267),
  [hyperme-sh/controlplane-tests#47](https://github.com/hyperme-sh/controlplane-tests/issues/47) and
  [hyperme-sh/hypermesh#109](https://github.com/hyperme-sh/hypermesh/issues/109)
- [FyberLabs/s3r.ch#745](https://github.com/FyberLabs/s3r.ch/issues/745): decision 17
- [FyberLabs/infra#3860](https://github.com/FyberLabs/infra/issues/3860): decision 17
- [hyperme-sh/controlplane-portal#268](https://github.com/hyperme-sh/controlplane-portal/issues/268): decision 17
- [hyperme-sh/auth-service#113](https://github.com/hyperme-sh/auth-service/issues/113): decision 17
- [hyperme-sh/plane#347](https://github.com/hyperme-sh/plane/issues/347): decision 17
- [hyperme-sh/visor#400](https://github.com/hyperme-sh/visor/issues/400): decision 17
- [hyperme-sh/spanopticon#120](https://github.com/hyperme-sh/spanopticon/issues/120): decision 17
