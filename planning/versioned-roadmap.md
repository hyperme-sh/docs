# Hypermesh delivery roadmap

## Host crash reporting order — November 17, 2026

Independent platform admission: [Host #237/#238](https://github.com/hyperme-sh/host/pull/238)
(v0 / S) prevents optional Go crash configuration from selecting an unsupported
monitor during agent startup. Linux/macOS supervision and the native sender
remain unchanged. Windows has an isolated monitor contract, not a completed Go
agent port. Container work stays with #232's existing owner.

[Host #229](https://github.com/hyperme-sh/host/issues/229) is complete through
[Host #231](https://github.com/hyperme-sh/host/pull/231) (`cb56ea19`): Go runtime
crashes produce only fixed sanitized events under accepted Host Terms, with no
raw persistence. [Visor #284](https://github.com/hyperme-sh/visor/issues/284) is
complete through [#285](https://github.com/hyperme-sh/visor/pull/285) (`20519d41`):
the guarded SDK has a distinct Host authority and dedicated OS cleanup identity.
Both final heads passed all applicable CI and complete clean Codex code/security
reviews; all findings are resolved.

[Host #230](https://github.com/hyperme-sh/host/issues/230) / [#233](https://github.com/hyperme-sh/host/pull/233)
(v0 / L) is complete for the direct macOS worker, merged at `fb7a01fa`.
All applicable CI, including the native macOS build and option contracts, passed;
complete final-head Codex code/security reviews are clean.
[Host #232](https://github.com/hyperme-sh/host/issues/232) (v0 / L) follows with
container-worker cleanup delegation that preserves namespace isolation and keeps
machine credentials on Host. Confidential-guest raw capture remains excluded.
The broader Hypermesh #80 parent retains other clients and configuration composition.

Container dependencies are [Visor #293/#294](https://github.com/hyperme-sh/visor/pull/294)
(v0 / M, shared signed challenge contract), then Host OS peer/transport binding,
then guarded worker recipes and launch/cleanup handling under #232 (v0 / L).
The [container sequence](design/host-crash-reporting.md#linux-container-dependency-order)
keeps contract completion separate from working container capture.

[The Host amendment](design/host-crash-reporting.md) records the owner's Terms-based
analytics decision; it does not change Visor consent. Raw dumps stay local,
installed cleanup is required before native raw capture, and collection/digest
activation remains disabled. No installation, shared manual run or release is
claimed.

Updated: 2026-11-15. Planning baseline and current implementation queue.
This page owns sequencing; linked designs own requirements. v0, v1 and v2 are
product increments, not package versions, release tags, or publication authority.
The older [version story](roadmap.md) and [v0 work packages](roadmap-v0-2026-09-28.md)
remain background; this page wins for the work assigned below.


## How work moves

Docs issues are meta work. They close when their requirements, practicality,
research questions, version targets and implementation owners are documented in
a merged PR with green CI and clean reviews. Closing a docs issue does not mean
its product feature is implemented. Implementation issues live in the owning
repository and close with their implementing PR. External decisions stay named
in this roadmap until the responsible party records an answer.

Normal PRs use unit and contract checks, with scoped CI smoke where applicable.
Full integration and shared TEST readiness belong to the registered nightly
adapters against main. Nobody manually starts or repeats that batch. A green
unrelated suite does not establish readiness. Nightly failures become new issues;
they do not hold merges or reopen completed implementation work.

Releases are tags ([decision 16](decisions/2026-11-27-v0-design-locks.md#16-release-and-compatibility)).
TEST runs the v0 latest tag of each service, and production promotes tags.
Compatibility is checked and signed off in the plan before a tag is cut, never
at deployment or rollout. Before v1 a minor tag may break compatibility of any
kind; patch and compatibility policy is phased in after the official v0
release. A release with schema changes rolls forward only and skips the
canary, and production downtime under one hour is acceptable before v1.
Service releases are container images selected for deployment by channel or
version tags. Record
and verify resolved image digests to identify the binaries built, tested or
released; this does not pin running TEST services. There is no per-service Python package
or snapshot distribution. The neutral accounting library is a separate public
consumer dependency tracked in [Billing #40](https://github.com/hyperme-sh/controlplane-billing/issues/40). Automatic TEST-channel image
publication from existing PR workflows is authorized.
Manual tag/release actions and production promotions still need authorization
for the specific action and version. No required GitHub reviewers or environment
approval gates are introduced by this roadmap.

## Queue convention: vertical slices

Queues are organized as vertical slices from data to user feature: each slice delivers one user-visible capability, and its issues are listed in implementation order, data layer first (data, service API, events/outbox, interface, contract tests). An issue lives in the slice where it is first needed; later slices refer to it and do not repeat it. The version marker stays the issue title prefix (`v0 [M]:`, `v1 [L]:`, `v2 [M research]:`); slices are recorded in this page and in the dispatch index ([FyberLabs/infra#921](https://github.com/FyberLabs/infra/issues/921)) and are not labels or milestones. A slice is done when its contract tests pass and the scoped CI smoke is green in each owner repository; nightly scenarios are registered by the slice and are never started by hand.

## Visor crash privacy — v0

[Docs #526](https://github.com/hyperme-sh/hypermesh-docs/issues/526), S, defines the
[private dump and per-report consent amendment](design/visor-crash-consent.md).
Raw dumps never upload; v0 consent is device-local. Existing client slice
[Visor #230](https://github.com/hyperme-sh/visor/issues/230) is closed.
[Visor #271](https://github.com/hyperme-sh/visor/issues/271) (M: raw expiry and
aggregate quotas) is implemented by [Visor #273](https://github.com/hyperme-sh/visor/pull/273).
Raw capture requires an installed owner cleanup service that survives logout;
one fixed account-profile directory, five report reservations and a 160 MiB budget are
enforced with native write limits and independent cleanup. Local installation
and scheduled observations are separate from implementation completion.
Backend retention and scoped requests [Infra #1784](https://github.com/FyberLabs/infra/issues/1784)
are complete through [Infra #1789](https://github.com/FyberLabs/infra/pull/1789).
Owner-authenticated registration preserves original capture time; whole-project
expiry removes native data before seven days and may remove younger reports early.
Managed sanitized backups expire or are deleted, and restore replays independent
deletion tombstones. Unsupported snapshots/processors remain refused.
[Hypermesh #80](https://github.com/hyperme-sh/hypermesh/issues/80) (M) retains
remaining client/Host and unsupported-platform implementation.
The selected machine-authenticated registration path is implemented through
[Plane #186](https://github.com/hyperme-sh/plane/pull/186),
[Plane #187](https://github.com/hyperme-sh/plane/pull/187),
[Infra #1815](https://github.com/FyberLabs/infra/pull/1815),
[Host #225](https://github.com/hyperme-sh/host/pull/225) and
[Visor #275](https://github.com/hyperme-sh/visor/pull/275): fresh enrolled owner
identity and a 60-second crash-only grant, declared project scope, immutable original UTC time and approved JSON
hash, then one unchanged upload after local approval. The Unix Host bridge is
one supported registration path; Windows uses the dedicated service described below.
Other unsupported platforms fail closed. An authenticated
client assertion is not physical crash or trusted-clock attestation. See the [registration boundary](design/visor-crash-consent.md).
Windows registration proceeds through shared protocol preparation
[Host #226](https://github.com/hyperme-sh/host/pull/226), then
[Host #227](https://github.com/hyperme-sh/host/issues/227) (v0, L: private
machine signing custody and a crash-only local service), then
[Visor #278](https://github.com/hyperme-sh/visor/issues/278) (v0, M:
approval-bound Windows transport and service identity checks).
The owner selected a dedicated LocalSystem signing service with a machine-owned
key and one allowlisted client SID. [Host #228](https://github.com/hyperme-sh/host/pull/228)
implements protected registry/DPAPI custody, durable renewal/rotation/retirement,
a crash-only pipe and disabled installation. [Visor #279](https://github.com/hyperme-sh/visor/pull/279)
verifies the service through SCM and pipe process identity before sending approved
metadata. Existing user-owned raw-dump cleanup remains separate. Native Windows
unit/contract checks run in disposable CI. Registration/collection configuration
and digest activation stay disabled; merged source does not claim installation.
Original scheduled registration [Infra #1434](https://github.com/FyberLabs/infra/issues/1434)
is closed. [Infra #1788](https://github.com/FyberLabs/infra/issues/1788) (M) owns
the cleanup-service fixture definition, implemented in [Infra #1803](https://github.com/FyberLabs/infra/pull/1803):
a disposable Linux/systemd guest under unprivileged software emulation in the
existing scheduled lane. Fixed account storage and live service IPC are required
before capture; raw data remains in the local disposable overlay. This defines
the fixture without claiming a scheduled result or physical/other-platform setup.
VM preparation is disabled; [Infra #1809](https://github.com/FyberLabs/infra/pull/1809)
tracks consolidation with moving GHCR delivery.
[Infra #1728](https://github.com/FyberLabs/infra/issues/1728)
tracks the existing native runtime failure.
Client and backend preparation may proceed independently after the design;
composition requires both. [Hypermesh #77](https://github.com/hyperme-sh/hypermesh/issues/77)
owns truthful public disclosure. Local AI crash analysis is v1 research, not v0.
[Infra #1707](https://github.com/FyberLabs/infra/issues/1707) is the active wrap-up;
closed #921 stays closed. No collection or digest billing activation is authorized.

## Agent task management — v1

The [project playbooks](design/agent-project-playbooks.md) define four selectable
styles, context-aware chunks, tool choices and worker handoffs for
[Visor #262](https://github.com/hyperme-sh/hypermesh-visor/issues/262).
[Docs #553](https://github.com/hyperme-sh/hypermesh-docs/issues/553) delivers the
specification (M); Conductor L1–L6 and Visor/IDE consumer issues own runtime
implementation in the linked dependency order. This does not enable execution,
change package versions or create release authority.

## Implementation queue update — 2026-11-15

The following PRs have merged with successful applicable GitHub Actions checks
and completed Codex code and security reviews. Infra's external Snyk checks
reported a quota error separately. This records source completion, not deployed
readiness; shared validation remains in the scheduled nightly batch.

| Owner issue | Merged work | Remaining dependency and next step |
|---|---|---|
| [s3r.ch#152](https://github.com/FyberLabs/s3r.ch/issues/152) | [Signed room tasks #512](https://github.com/FyberLabs/s3r.ch/pull/512), then [Infra nightly registration #1526](https://github.com/FyberLabs/infra/pull/1526) | Bot observation/delivery remains in [#447](https://github.com/FyberLabs/s3r.ch/issues/447) and [#151](https://github.com/FyberLabs/s3r.ch/issues/151). The isolated browser harness does not establish deployed authentication, Gun or bot delivery. |
| [s3r.ch#301](https://github.com/FyberLabs/s3r.ch/issues/301) | Frontend PRs [#509](https://github.com/FyberLabs/s3r.ch/pull/509), [#510](https://github.com/FyberLabs/s3r.ch/pull/510), [#511](https://github.com/FyberLabs/s3r.ch/pull/511), [#513](https://github.com/FyberLabs/s3r.ch/pull/513), [#514](https://github.com/FyberLabs/s3r.ch/pull/514), [#515](https://github.com/FyberLabs/s3r.ch/pull/515), [#516](https://github.com/FyberLabs/s3r.ch/pull/516), [#517](https://github.com/FyberLabs/s3r.ch/pull/517), in that order; [ACL #161](https://github.com/hyperme-sh/acl-service/pull/161) adds current-membership checks | Finish item-key publication/delivery, binding media to independent group keys, share/unshare composition and the registered nightly scenario. These component merges do not complete the umbrella issue. |
| [Infra #1261](https://github.com/FyberLabs/infra/issues/1261), [#1275](https://github.com/FyberLabs/infra/issues/1275) | [Public operator declaration #1554](https://github.com/FyberLabs/infra/pull/1554) | Declaration remains disabled. Private-key provisioning, first admission and hosted reader registration remain separate owner work. |
| [Infra #993](https://github.com/FyberLabs/infra/issues/993) | [API base-image provenance #42](https://github.com/hyperme-sh/controlplane-api/pull/42) and [Debian source bundle #43](https://github.com/hyperme-sh/controlplane-api/pull/43) | Continue the remaining source/legal and publication work; this partial merge does not complete the public distribution program. |
| Auth and Payment challenge storage | [Auth #61](https://github.com/hyperme-sh/auth-service/pull/61), [Payment #101](https://github.com/hyperme-sh/payment-service/pull/101) and [Infra #1574](https://github.com/FyberLabs/infra/pull/1574) implement owner PostgreSQL. Payout wallet proofs are cut by the [2026-11-27 decisions](decisions/2026-11-27-v0-design-locks.md) | [Infra #1316](https://github.com/FyberLabs/infra/issues/1316) remains the separate production data scope. Legacy Redis/Celery workloads and exporter retirement remain outside this proof migration. |

Contacts merged in dependency order: [SociACL #203](https://github.com/FyberLabs/SociACL/pull/203)
(browser sealing and explicit acceptance), [s3r.ch #518](https://github.com/FyberLabs/s3r.ch/pull/518)
(contact inbox panel), then [Infra #1558](https://github.com/FyberLabs/infra/pull/1558)
(isolated UI and real browser-crypto nightly registration), also merged. [s3r.ch #411](https://github.com/FyberLabs/s3r.ch/issues/411)
continues to own descriptor discovery, vault/session composition and authenticated
messaging. The panel is not mounted for live use; synthetic adapters do not
complete those boundaries.

[Infra #1557](https://github.com/FyberLabs/infra/pull/1557) implements the disabled
recovery and standby drill for [#1313](https://github.com/FyberLabs/infra/issues/1313)
and [#1318](https://github.com/FyberLabs/infra/issues/1318). Current-head CI and both
Codex reviews govern its source merge. Provisioning remains off; capacity
[#1319](https://github.com/FyberLabs/infra/issues/1319) and deployment inputs remain
separate work.

The owner selected provider-managed wallet signing on 2026-11-15 for the v1 shared
vault [Visor #37](https://github.com/hyperme-sh/hypermesh-visor/issues/37). Its
[design PR #153](https://github.com/hyperme-sh/hypermesh-visor/pull/153) now binds
exact-operation confirmation, provider/account isolation, uncertain-result
reconciliation and threat controls to that choice. Concrete provider selection
and implementation follow the SociACL operation/lease contract; no signing or
wallet transactions are enabled by the design.

## Fiat-only payments and public accounting

Decided 2026-11-27 and narrowed 2026-11-29 ([decisions 1 to 3](decisions/2026-11-27-v0-design-locks.md#1-payments-are-fiat-only)):
decision 1 covers Fyber's hosted network. Since 2026-11-30 hosted payments use
Stripe Connect only, with no Stripe Checkout ([Connect-only decision](decisions/2026-11-30-connect-only-payments.md)): renters pay
in USD by credit card through Stripe Connect's card payment flow and hosts are paid in USD through
Stripe Connect. The hosted
network has no wallet-funded USDC, stablecoin Checkout, onramp or Base payout
rail in v0. Hosted USDC is planned later work and needs its own design before
code. The SIWE payout-wallet binding stays cut ([decision 3](decisions/2026-11-27-v0-design-locks.md#3-no-siwe-payout-wallet-binding)).
SIWE sign-in stays for s3r.ch, with its challenges in the Auth Postgres and no
Redis. The earlier hosted wallet and USDC designs (Payment #100, #102 to #109)
are superseded as v0 designs; a future hosted USDC design starts fresh. The
controlplane-sdk wallet, USDC and SIWE APIs belong to the crypto SDK, a
separate planned system, and are not cut by this lock. Enterprise quota units
stay separate from hosted money.

SDK public language qualification remains
[SDK #3](https://github.com/hyperme-sh/controlplane-sdk/issues/3).
Its first bounded slice is [SDK #50](https://github.com/hyperme-sh/controlplane-sdk/issues/50)
([PR #51](https://github.com/hyperme-sh/controlplane-sdk/pull/51)), **v1/M**:
compile the full TypeScript/Kotlin REST clients and Swift package (that slice
omitted wallet routes; those APIs belong to the crypto SDK and are not cut by
lock 1) and retain compiler fixes in generation. Deterministic regeneration,
gRPC and remaining consumer/package qualification stay under #3.
The next bounded slice is [SDK #52](https://github.com/hyperme-sh/controlplane-sdk/issues/52)
([PR #54](https://github.com/hyperme-sh/controlplane-sdk/pull/54)), **v1/M**:
run the pinned REST generator twice, compare complete inventories and bytes,
and preserve canonical operations and compatibility aliases.
[SDK #53](https://github.com/hyperme-sh/controlplane-sdk/issues/53), **v1/L**,
is implemented by [SDK PR #55](https://github.com/hyperme-sh/controlplane-sdk/pull/55):
immutable protocol-owner provenance, pinned flat/namespaced Python gRPC generation,
auth-example contracts, accurate license/repository metadata and explicit source
versus wheel boundaries. Native REST compilation and deterministic regeneration
remain the preceding slices. No package version or provider activation changes.
[Infra #1578](https://github.com/FyberLabs/infra/issues/1578) stages the exact neutral
accounting source candidate for `hyperme-sh/controlplane-accounting`, preserving
`controlplane-accounting==0.6.0`. The owner separately authorized source publication:
[controlplane-accounting](https://github.com/hyperme-sh/controlplane-accounting)
is public at initial commit `84350a1cda06f7ff838f292fe39c06750b3f1972`.
Anonymous download matches all 16 reviewed source/CI files, and
[public unit CI passed](https://github.com/hyperme-sh/controlplane-accounting/actions/runs/43774998667).
PyPI publication remains [Infra #993](https://github.com/FyberLabs/infra/issues/993),
alongside its other repository/image work. It needs an owner-configured publisher
and specific authorization for version 0.6.0. No package publication, version
advance or manual release occurred.

## Size and confidence

Sizes describe engineering scope, including contracts, tests and documentation;
they are not elapsed-time promises. S: one bounded change in one owner. M: several
modules or one adapter. L: several services or a durable state machine. XL: a
program that must split before implementation. Research is sized separately from
the feature it informs. Confidence is high when a contract and owner exist,
medium when one consequential design question remains, and low when feasibility
depends on an experiment or external agreement.

## v0 — Finish the foundation

Deliver a coherent installable product and operator instructions using the
existing payment policy. New speculative markets and physical control do not
expand this increment.

| Work | Size / confidence | Owner and dependency | Completion and practicality |
|---|---|---|---|
| Accounting isolation and open-source preparation (#483) | XL / medium; interface L, each consumer M–L, small cleanup S | [Accounting design](design/accounting-isolation.md); billing owns extraction, payment-service owns hosted adapter; public images and remaining Apache repositories are [infra#993](https://github.com/FyberLabs/infra/issues/993) | Practical with explicit neutral units and idempotency. Consumer imports, container images and credentials must be checked individually. A docs merge does not publish repositories or images. hypermesh and hypermesh-docs stay private; public docs come later. |
| Service channel migration (#486) | L / high; each validator/consumer M | Spanopticon, host, plane, AIuditor, user-service, pricing, shared release tooling; [migration order](#service-channel-migration) | Fix validators before teaching tag support as available. Keep the cross-repo migration open in its implementation home. |
| Release admission and artifact qualification (#329) | L / medium | Spanopticon and shared workflows; [release work](#release-and-production-work) | Preserve current package versions. Historical component counts are not current release completion. Qualify fresh artifacts without requiring an earlier stable release. |
| Production startup configuration (#385) | L / high | Infra owns setup/reset; identity, tenancy and app owners own grants | Deterministic organizations, immutable external subject binding, idempotent retries, no matching-email elevation. Implement before production use; close code issue on merge. |
| Stripe access and counsel decisions (#129, #205) | S for preparing requests; external duration unknown | Account owner, counsel and tax adviser; [payments.md](../public-bundle/payments.md) (counsel questions stay private) | v0 checkout is USD through Stripe and v0 payouts are USD bank payouts through Connect. The stablecoin renter method, the onramp and USDC host payouts are post-v0 and must not block the USD work. No legal conclusion follows from Stripe integration. |
| Flags and experiments | L / medium | PR #500 and its phase-1 owner issues | Useful once traffic exists. Integrate existing first-party events, bounded cached configuration and stable assignment. Production release authority is unchanged. |
| Fiat lease checkout (go-live blocker; slices 1 and 2) | L / medium | payment-service, plane, billing client, portal; infra for TEST wiring | v0 renter payment is a USD card payment through Stripe Connect's card payment flow, with no Stripe Checkout ([Connect-only decision](decisions/2026-11-30-connect-only-payments.md)). Payment is confirmed in the owning service's own transaction, with its outbox event written in the same transaction and idempotency keys on every provider write. Failure refunds use the existing 30 percent / 15 minute rule. No dependency on the stablecoin path. |
| Money safety and event delivery (slice 6) | M each / high | Every service that publishes events; controlplane-events | Each service writes events to its own outbox in the same transaction as the state change; an authenticated HTTP relay delivers them to the consumer's inbox, which removes duplicates by event id. Service Bus, Kafka and the shared event log are removed. |
| Production platform and edge hardening (slices 4 and 5) | L / medium | Infra, plane, gateway, ticket library | P1–P7 of the [production roadmap](prod-infra-buildout-roadmap-2026-11-05.md) as CI contracts and nightly suites, one TLS edge per profile, asymmetric ticket signing. |
| s3r.ch sign-in (slice 3) | M / high | Infra, auth-service, user-service | SIWE and identity-provider options declared in configuration and tested, so sign-in options do not regress. |

### Service-channel migration

The source audit on 2026-11-12 found Spanopticon `scripts/new_plane.py` still
rejecting tags. This is a known implementation gap, not permission to deploy by
digest. In order:

1. Spanopticon and shared publisher validators accept version/channel image
   references while preserving binary verification. Host, plane and AIuditor
   agree on the runtime-image contract. User-service handles closure images.
2. Update generator, Helm and Compose templates and their negative/positive
   contracts. Pricing stops generating digest-bump consumer PRs. Gateway and
   payment-service consume the channel configuration.
3. Update active operator examples only after their owner supports the contract.
   TEST uses its moving channel; production follows the existing authorized
   promotion policy. Historical files remain unchanged.

### Release and production work

The [2026-11-27 deploy model](decisions/2026-11-27-v0-design-locks.md#deploy-model) applies to everything in this
section. Container deploys are decoupled from Terraform and Ansible. Any
infrastructure change a release needs ships first, harmless to current prod.
Releases add no state, fixtures, interfaces or rollout requirements the design
does not describe. The canary system below stays and is being fixed (decision
13): it must not depend on PostgreSQL connection reservations or on fixtures
the design does not declare. Before v1 there is no migration or
backward-compatibility handling, so the schema-compatibility work that stood
here is struck.

The v0 release work is contract admission, dependency metadata, first-release
bootstrap, qualified downloadable bundles and independent service
updates. It is not a shared package-version bump. The previous 14-of-30 record
is historical and cannot serve as a current progress denominator.

Production startup requirements stay in
[production gap 9](prod-infra-buildout-roadmap-2026-11-05.md#gap-9-production-startup-identity-and-organization-fixtures).
Infra must declare separate company and platform scopes, reuse the configured
Entra account, and bind distinct Keycloak, platform and organization grants to
immutable identifiers. s3r.ch keeps its SEA identity and links external login.
Missing identifiers are configuration inputs, never values to invent.

#### Pre-v1 schema compatibility — struck 2026-11-27

Struck by the [pre-v1 compatibility rule](decisions/2026-11-27-v0-design-locks.md#pre-v1-compatibility-rule). Before v1 there
are no schema-compatibility canaries, interrupted-expansion handling, forward
repair or code rollback without schema downgrade. [Infra #1960](https://github.com/FyberLabs/infra/issues/1960)
and its adapters are not v0 work. Canary work continues under
[Infra #1957](https://github.com/FyberLabs/infra/issues/1957) without them.

#### Pre-v1 independent patch reconciliation — November 19, 2026

Deferred by [decision 16](decisions/2026-11-27-v0-design-locks.md#16-release-and-compatibility):
patch policy is phased in after the official v0 release.

[Infra #1961](https://github.com/FyberLabs/infra/issues/1961) (pre-v1 / L),
implemented by [PR #2207](https://github.com/FyberLabs/infra/pull/2207), follows
the shared contract and runner. The existing admitted release path gains
per-unit durable state, persistent overlap reservations, isolated preflight,
bounded exposure, post-cutover burn-in and rejected-build tracking. Interrupted
attempts restore verified baseline routing before another candidate proceeds;
unsafe recovery retains its reservation. Non-overlapping units can proceed
independently within the shared state domain.

App Service and Container Apps use their existing decision functions. VM,
worker and single-writer hooks require fencing; distributed cohorts use explicit
set/verify/restore hooks. The [implementation runbook](https://github.com/FyberLabs/infra/blob/main/docs/production-patch-reconciliation.md)
defines the adapter contract and shared-filesystem limitation. This does not
change the current production workflow's serialization or authorize deployment.

[Infra #1967](https://github.com/FyberLabs/infra/issues/1967) still owns concrete
owner entrypoints, shared state provisioning, complete resource bindings,
measured thresholds and scheduled registration after the corresponding owner
slices. #1963 supplies the s3r.ch reference wiring; #1968 supplies coordinated
minor/major cutover. The new patch configuration is disabled and unbound,
billing remains disabled, and foundation deployment work remains separate.

#### Pre-v1 broker canary continuity — November 19, 2026

[Keycloak #39](https://github.com/hyperme-sh/controlplane-keycloak/issues/39)
(pre-v1 / M), implemented by [PR #41](https://github.com/hyperme-sh/controlplane-keycloak/pull/41),
follows Infra #1958 and #1960. The owner contract checks attributed discovery
and signing keys, declared code/PKCE clients, verified refresh-session continuity,
conservative realm compatibility and fenced single-writer recovery.

The existing disposable CI realm checks both declared clients, wrong-client
refresh refusal, a compatible realm metadata patch and reversion, and retained
signing/session state through process interruption. Offline tests use named
observation and claim doubles. The native fixture uses one pinned engine and
H2; it does not qualify production PostgreSQL or engine-version skew. The
[owner contract](https://github.com/hyperme-sh/controlplane-keycloak/blob/main/docs/canary-contract.md)
defines the distinction and requires refusal when attribution or safe recovery
is unavailable. Existing `keycloak-native` nightly registration discovers the
new cases without a manual batch run.

Infra #1967 retains concrete owner adapters, credential and route bindings,
production schema qualification, durable fencing and measured thresholds.
Auth #78, User #111 and API Keys #42 can consume this broker contract in their
respective dependency order. Billing and inactive production bindings remain
disabled; foundation deployment work is unchanged.

#### Pre-v1 Storage and archive continuity — November 19, 2026

[Core #105](https://github.com/hyperme-sh/controlplane-core/issues/105)
(pre-v1 / M) follows Infra #1958 and #1960. [Core PR #107](https://github.com/hyperme-sh/controlplane-core/pull/107)
adds disabled Storage target bindings, a bounded synthetic record, expiry-aware
operations, independent conditional cleanup, authority refusal and cross-build
CRUD checks. The offline codec contract compares actual baseline/current source
with an explicit file-provider double and identical locked dependencies.

[Infra PR #2241](https://github.com/FyberLabs/infra/pull/2241) extends the existing
scheduled Core fixture for queue age, committed inbox/failed acknowledgement,
duplicate suppression and previous-wheel resume of candidate-created state.
It builds the exact candidate and first-parent owner wheels. Receiver and owner
use separate transactions in one disposable schema, with a callback transport;
this does not qualify deployed receiver isolation or HTTP authentication.
The [owner contract](https://github.com/hyperme-sh/controlplane-core/blob/main/docs/owner-canary-contracts.md)
and [fixture contract](https://github.com/FyberLabs/infra/blob/main/docs/testing/nightly/core-outbox.md)
define these limits. Merge Core before its Infra runner update.

[Infra #1967](https://github.com/FyberLabs/infra/issues/1967) retains private
baseline/candidate route bindings, scoped credentials, durable run descriptors,
independent cleanup scheduling, measured thresholds and wider version windows.
Each host service retains its archive adapter coverage. No shared validation is
run by hand; scheduled results remain distinct from implementation completion.
Production billing and inactive bindings stay disabled. Foundation deployment
work remains untouched.

#### Pre-v1 self-use authority canaries — November 19, 2026

[Contract Authority #10](https://github.com/hyperme-sh/contract-authority/issues/10)
(pre-v1 / M) follows Infra #1958 and #1960. [Owner PR #11](https://github.com/hyperme-sh/contract-authority/pull/11)
adds authenticated fixed-policy/build attribution, disabled observation bindings,
strict decision/refusal checks and explicit-column inserts. Original contract IDs,
terms and one-hour expiry remain unchanged. Plane retains person, membership,
host eligibility and admission ownership; no financial policy is added.

[Infra PR #2265](https://github.com/FyberLabs/infra/pull/2265) extends the existing
scheduled authority fixture with checked-in subjects/leases and separate locked
baseline/current environments. It checks owner migration idempotence, both-direction
record compatibility, old-code rollback retaining the current database, restart,
changed-party/cross-tenant refusal and the original expiry boundary. ASGI transport
and the expiry clock are explicit substitutions. The optional-column PR contract
is a schema double; no new production DDL transition or older positional-writer
compatibility with that expansion is claimed.

The [owner contract](https://github.com/hyperme-sh/contract-authority/blob/main/docs/canary-contract.md)
and [fixture description](https://github.com/FyberLabs/infra/blob/main/config/fixtures/contract-authority/README.md)
define the checks and limits. Merge owner before Infra registration.
[Infra #1967](https://github.com/FyberLabs/infra/issues/1967) retains live runtime,
TLS/identity/credential bindings, real schema-transition qualification, measured
thresholds and supported version windows. Scheduled results remain distinct from
implementation completion. Billing and live canary bindings stay disabled;
foundation deployment work is untouched.

### Events canary delivery and replay (pre-v1 / M)

[Events #57](https://github.com/hyperme-sh/controlplane-events/issues/57) follows
Infra #1958 and Core #105 under [Infra #1967](https://github.com/FyberLabs/infra/issues/1967).
[Events PR #58](https://github.com/hyperme-sh/controlplane-events/pull/58) adds
inactive, tenant-scoped worker preflight and bounded pending/lag/retry observations.
A nonprivileged runtime role must differ from the declared migration owner; forced
RLS and missing/no-progress observations fail closed. No installed binding enables
production billing.

[Infra PR #2281](https://github.com/FyberLabs/infra/pull/2281) extends the scheduled
isolated `events-postgres` lane with current/first-parent owner builds, an
authenticated HTTP inbox, lost acknowledgement after commit, bounded retry,
rollback replay, deduplication and restart checks. Its declared synthetic stream
and separate publisher/receiver schema credentials belong only to the run-labelled
disposable database. Setup, readiness and cleanup are checked into Infra.

Merge order is Events, Infra, then this roadmap update after green PR CI and
complete Codex code/security reviews. Close #57 after the implementation merges;
future scheduled failures become new issues. The isolated fixture does not qualify
shared TEST or production. Billing and digest activation remain disabled; foundation
deployment work remains with its existing owner.

### User identity and reader canary (pre-v1 / M)

[User #111](https://github.com/hyperme-sh/user-service/issues/111) follows Keycloak
#39 and Infra #1960 under [Infra #1967](https://github.com/FyberLabs/infra/issues/1967).
[User PR #118](https://github.com/hyperme-sh/user-service/pull/118) adds a disabled
synthetic identity binding, bounded HTTP preflight and durable command replay.
Account status, exact membership, cross-tenant refusal and existing wallet
ownership are checked before a write. Repeats and later restart/rollback checks
must preserve the original committed command result.

[Infra PR #2292](https://github.com/FyberLabs/infra/pull/2292) registers current and
first-parent User owners with both generations of Auth's member reader and
Verification's bounded response reader in the existing scheduled `user-consumers`
lane. It also checks committed directory archive delivery, lost acknowledgement,
restart and duplicate-safe resume. Fixed synthetic identities, separate credentials,
setup, readiness and cleanup are owned by the declared disposable Infra fixture.

The fixture mounts actual private routers, tests Verification's reader helper,
and uses a same-schema archive inbox. These substitutions do not establish full
browser authentication, independent archive storage or deployed readiness. Live
route/identity/credential bindings, wider version windows and measured thresholds
remain under #1967. Merge User, Infra, then docs with green CI and complete Codex
code/security reviews; close #111 after implementation merges. Billing and digest
activation remain disabled. Foundation deployment work remains with its owner.

### Auth session and scope canary (pre-v1 / M)

[Auth #78](https://github.com/hyperme-sh/auth-service/issues/78) follows Keycloak
#39 and User #111 under [Infra #1967](https://github.com/FyberLabs/infra/issues/1967).
[Auth PR #80](https://github.com/hyperme-sh/auth-service/pull/80) adds bounded,
disabled-by-default retained-session checks and an explicit issuer-inactivity
refusal. A generic expired-credential denial cannot satisfy the logout check.
Original subject, member, tenant, session reference and second-factor time must
remain unchanged across revisions; wrong-tenant access must fail.

[Infra PR #2317](https://github.com/FyberLabs/infra/pull/2317) adds the scheduled
`auth-consumers` fixture for baseline/current Auth images and current User,
retained credentials through rollback/restart, refresh, membership revocation,
owner outage, issuer logout and archive replay after a lost acknowledgement.
Infra owns the fixed identities, private fixture credentials and cleanup.

The local Keycloak realm explicitly supplies the declared tenant claim. Ordinary
tenantless callback/refresh currently conflicts with Auth's non-null outbox
partition and is tracked in [Auth #81](https://github.com/hyperme-sh/auth-service/issues/81)
(pre-v1 / M). Resolve that owner storage contract without inventing customer
membership, then extend the scheduled cases. The scoped fixture does not close
that gap. External brokers, MFA enrollment, production route/credential bindings,
wider version windows and measured thresholds remain under #1967.

Merge Auth, Infra, then docs with green CI and complete final-head Codex code and
security reviews. Billing and digest activation remain disabled. Foundation
deployment work remains with its existing owner.

### v0 vertical slices

Each slice lists its owner issues in implementation order, data layer first. Issues keep their exact titles; the version prefix is the marker. Status lives in the issues and in the dispatch index.

#### Slice 1: Renter pays for a lease in USD (go-live blocker)

**Outcome:** A renter pays for a lease by card in USD and the lease opens only after the payment is confirmed; a host failure refunds by the 30 percent / 15 minute rule.

1. `data` [hyperme-sh/payment-service#71](https://github.com/hyperme-sh/payment-service/issues/71) — payout obligation created without depending on event delivery; idempotency key on every provider write
2. `data+api` [hyperme-sh/payment-service#73](https://github.com/hyperme-sh/payment-service/issues/73) — USD Checkout for the pending quote, confirmation in one transaction, refund rule wiring, obligation without wallet or USDC atoms
3. `events` [hyperme-sh/payment-service#72](https://github.com/hyperme-sh/payment-service/issues/72) — events leave only through the outbox, written in the same transaction
4. `config` [hyperme-sh/plane#97](https://github.com/hyperme-sh/plane/issues/97) — take rates from one configuration source for both services, with a contract test (payment-service half in #71)
5. `data+api` [hyperme-sh/plane#100](https://github.com/hyperme-sh/plane/issues/100) — lease payment, start, refund and contract confirmation decided only in the plane's transaction
6. `events` [hyperme-sh/plane#101](https://github.com/hyperme-sh/plane/issues/101) — plane events through the outbox in the same transaction
7. `api` [hyperme-sh/controlplane-billing#31](https://github.com/hyperme-sh/controlplane-billing/issues/31) — client: hosted checkout URL and payment status
8. `api` [hyperme-sh/plane#102](https://github.com/hyperme-sh/plane/issues/102) — create lease through the USD route; open on the payment event; sweep for missed events
9. `api` [hyperme-sh/payment-service#70](https://github.com/hyperme-sh/payment-service/issues/70) — Stripe webhook event dedupe and settle-call contract tests (the refund rule tests are in #73)
10. `ui` [hyperme-sh/controlplane-portal#113](https://github.com/hyperme-sh/controlplane-portal/issues/113) — Pay button and return page (coordinate with the capability gating in #93, slice 8)
11. `ops` [FyberLabs/infra#726](https://github.com/FyberLabs/infra/issues/726) — TEST wiring of the Stripe sandbox for the renter and the host owner
12. `nightly` [FyberLabs/infra#956](https://github.com/FyberLabs/infra/issues/956) — register the checkout scenario in the nightly batch

**Gaps:** none open after the issues above; the USD checkout issues cover payment-service, the plane, the billing client, the portal and the nightly scenario.

**Done check:** contract tests: create returns the stored USD amount and sends an idempotency key on every provider call; confirmation, processed-event record and outbox row commit or roll back together; replay gives one charge; 30 percent used or less (or a lease under 15 minutes) is a full refund; both services resolve the same take rate; no route or default names USDC. Scoped CI smoke: unit and contract CI green in all six repositories with the stablecoin, onramp and USDC switches unset. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 2: Host is paid in USD

**Outcome:** A host whose lease delivered is owed its USD share in cents and the existing Connect transfer path pays it, without a wallet.

1. `data` [hyperme-sh/payment-service#71](https://github.com/hyperme-sh/payment-service/issues/71) — obligation record and idempotency (slice 1)
2. `data` [hyperme-sh/payment-service#73](https://github.com/hyperme-sh/payment-service/issues/73) — obligation accepts a USD host with no wallet or USDC atoms (slice 1, item 6)
3. `api` [hyperme-sh/plane#100](https://github.com/hyperme-sh/plane/issues/100) — lease outcome facts handed to payment-service (slice 1)
4. `ops` [FyberLabs/infra#726](https://github.com/FyberLabs/infra/issues/726) — host-owner sandbox settlement in TEST (slice 1)
5. `ui` [hyperme-sh/hypermesh#46](https://github.com/hyperme-sh/hypermesh/issues/46) — host payout copy: USD bank payouts only (docs change is hypermesh-docs#511)

**Gaps:** no separate new issue. The host payout pages and the Connect transfer code exist; the missing piece is the optional wallet and atoms, which is in payment#73.

**Done check:** contract tests: a USD obligation with no wallet is accepted and becomes a Connect transfer in cents through the existing dispatcher, never reported as a USDC payout; the host earnings view renders net cents when atoms are absent. Scoped CI smoke: payment-service and hypermesh unit and contract CI green. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 3: s3r.ch user signs in with SIWE or an identity provider

**Outcome:** An s3r.ch user signs in with a wallet (SIWE) or a linked identity provider and keeps the same SEA identity.

1. `data` [hyperme-sh/auth-service#52](https://github.com/hyperme-sh/auth-service/issues/52) — SIWE challenge store behind an interface (Redis only for challenges; compare with a Postgres table). Update 2026-11-14: Redis is dropped; SIWE challenges move to the Auth Postgres ([auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59)) and payout-address challenges to the Payment Postgres ([payment-service#97](https://github.com/hyperme-sh/payment-service/issues/97)).
2. `events` [hyperme-sh/auth-service#53](https://github.com/hyperme-sh/auth-service/issues/53) — token issue and its event in one transaction
3. `events` [hyperme-sh/user-service#95](https://github.com/hyperme-sh/user-service/issues/95) — user records and their events in one transaction
4. `config` [FyberLabs/infra#951](https://github.com/FyberLabs/infra/issues/951) — SIWE and OIDC login options declared in Terraform app settings and generated config, with tests
5. `nightly` [FyberLabs/infra#923](https://github.com/FyberLabs/infra/issues/923) — existing: startup identity and linked-login browser flows

**Gaps:** none. The linked-login owner slice (s3r.ch#363) is closed.

**Done check:** contract tests: a challenge is single-use and expires; the generated s3r.ch configuration declares every login option and a missing one fails the test; token issue rolls back with its outbox row. Scoped CI smoke: auth-service, user-service and infra unit and contract CI green. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 4: Safe edge and ticket trust

**Outcome:** Public traffic enters through one TLS edge per profile, and a compromised gateway cannot mint lease tickets.

1. `data` [hyperme-sh/hypermesh-ticket#31](https://github.com/hyperme-sh/hypermesh-ticket/issues/31) — Ed25519 sign and public-key verify; only Ed25519 tickets are accepted, with no overlap period
2. `data+api` [hyperme-sh/plane#96](https://github.com/hyperme-sh/plane/issues/96) — plane signs with the asymmetric key; tunnel pull carries no private key
3. `api` [hyperme-sh/gateway#56](https://github.com/hyperme-sh/gateway/issues/56) — verify with the public key; keep the WireGuard private key on the gateway
4. `config` [FyberLabs/infra#955](https://github.com/FyberLabs/infra/issues/955) — signing key by vault reference; public key to the gateway
5. `config` [FyberLabs/infra#937](https://github.com/FyberLabs/infra/issues/937) — HAProxy: replace client-supplied forwarding headers, add a rate limit
6. `config` [FyberLabs/infra#938](https://github.com/FyberLabs/infra/issues/938) — one TLS edge per profile
7. `config` [FyberLabs/infra#957](https://github.com/FyberLabs/infra/issues/957) — publish the production static Worker by channel tag, not digest (split out of infra#949)
8. `config` [FyberLabs/infra#939](https://github.com/FyberLabs/infra/issues/939) — restrict the hyperme.sh origin to Cloudflare (after its DNS record)
9. `config` [FyberLabs/infra#936](https://github.com/FyberLabs/infra/issues/936) — coturn host firewall, limits and certificate renewal
10. `docs` [hyperme-sh/hypermesh-docs#509](https://github.com/hyperme-sh/hypermesh-docs/issues/509) — edge-profile and router-credential wording
11. `api` [hyperme-sh/controlplane-api#47](https://github.com/hyperme-sh/controlplane-api/issues/47) — startup check for both secrets; previous-value settings removed
12. `api` [hyperme-sh/gateway#58](https://github.com/hyperme-sh/gateway/issues/58) — the gateway refuses to start on a missing or weak exchange secret or internal token
13. `api` [hyperme-sh/controlplane-edge#60](https://github.com/hyperme-sh/controlplane-edge/issues/60) — the edge refuses to start on the same
14. `config` [FyberLabs/infra#3859](https://github.com/FyberLabs/infra/issues/3859) — exchange secret and internal token stay Key Vault references; staged rotation removed

Dropped by [decision 16](decisions/2026-11-27-v0-design-locks.md#16-release-and-compatibility): rotation overlap for the exchange secret and internal token ([controlplane-identity#33](https://github.com/hyperme-sh/controlplane-identity/issues/33), [controlplane-api#36](https://github.com/hyperme-sh/controlplane-api/issues/36), [FyberLabs/infra#972](https://github.com/FyberLabs/infra/issues/972)). Before v1 a secret change is a restart with the new value, and downtime under one hour is acceptable. The shipped overlap is removed under [controlplane-identity#44](https://github.com/hyperme-sh/controlplane-identity/issues/44), controlplane-api#47 and infra#3859.

**Gaps:** the ticket library, gateway and infra key-delivery follow-ups are listed above. The edge-configuration secrets (`API_KEY_EXCHANGE_JWT_SECRET` and `API_KEYS_INTERNAL_TOKEN`) named in plane#96 are items 11 to 14: infra generates and delivers them by Key Vault reference, and the shared settings, gateway and edge carry the startup check. There is no rotation window.

**Done check:** contract tests: a gateway with only the public key verifies and cannot mint; a ticket not signed with Ed25519 is rejected; rendered configuration has no inline signing key and no fallback flag; HAProxy configuration strips client forwarding headers; the gateway and the edge refuse to start on a missing, short or default exchange secret or internal token, and a bearer minted with a previous secret is refused. Scoped CI smoke: unit and contract CI green in ticket, plane, gateway and infra. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 5: Production platform is ready for cutover

**Outcome:** The production platform restores within the 4-hour RPO and 2-hour RTO, and every service connects only to its own database.

1. `data` [FyberLabs/infra#935](https://github.com/FyberLabs/infra/issues/935) — TEST PostgreSQL data survives applies (data disk, offsite dump target)
2. `data` [FyberLabs/infra#945](https://github.com/FyberLabs/infra/issues/945) — Flexible Server module, one database per service, per-owner roles
3. `data` [hypermesh-contract-authority#6](https://github.com/hyperme-sh/hypermesh-contract-authority/issues/6) — v0: store self-use contracts in PostgreSQL instead of a SQLite file (its own database, no SQLite left)
4. `config` [infra#975](https://github.com/FyberLabs/infra/issues/975) — the contract authority's database and the TEST self-use Compose without the SQLite volume
5. `config` [FyberLabs/infra#959](https://github.com/FyberLabs/infra/issues/959) — write-protect production release tags in the container registry; deploys stay by tag
6. `data` [FyberLabs/infra#944](https://github.com/FyberLabs/infra/issues/944) — connection matrix as a CI contract over subnets, private DNS and roles
7. `data` [FyberLabs/infra#946](https://github.com/FyberLabs/infra/issues/946) — scheduled scratch-target restore check
8. `api` [FyberLabs/infra#948](https://github.com/FyberLabs/infra/issues/948) — Container Apps service contracts and bootstrap configuration
9. `nightly` [FyberLabs/infra#947](https://github.com/FyberLabs/infra/issues/947) — P5 migration, cross-owner denial, pending-event recovery and duplicate-delivery suites in nightly
10. `ops` [FyberLabs/infra#950](https://github.com/FyberLabs/infra/issues/950) — monitoring map, dependency graph and cutover runbook as checked-in contracts

**Gaps:** none; no user interface layer applies.

**Done check:** contract tests: the connection matrix has no cross-owner path; every owner role can reach only its database; the contract authority has its own database and no shipped or rendered configuration holds a SQLite path; the restore check fails when a scratch restore exceeds the RPO or RTO; the runbook parses and names every gate. Scoped CI smoke: infra unit and contract CI green. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 6: Retire the shared event log and archived sources

**Outcome:** Events travel only through each service's outbox and HTTP relay into the consumer's inbox, and nothing depends on Kafka, Service Bus or the archived Panopticon repository.

1. `data` [hyperme-sh/controlplane-events#44](https://github.com/hyperme-sh/controlplane-events/issues/44) — registry and README on one contract; shared `controlplane_events` log retired or receiver-side only
2. `events` [hyperme-sh/payment-service#68](https://github.com/hyperme-sh/payment-service/issues/68) — remove the Service Bus delivery path
3. `events` [hyperme-sh/plane#95](https://github.com/hyperme-sh/plane/issues/95) — remove the Service Bus consumer and sender paths
4. `events` [hyperme-sh/aiuditor#84](https://github.com/hyperme-sh/aiuditor/issues/84) — outbox in the same transaction (feature-neutral; no other slice needs it first)
5. `config` [FyberLabs/infra#934](https://github.com/FyberLabs/infra/issues/934) — remove Kafka and Service Bus from TEST and the production scaffold
6. `config` [FyberLabs/infra#940](https://github.com/FyberLabs/infra/issues/940) — TEST Compose source off the archived repository
7. `docs` [hyperme-sh/hypermesh-docs#507](https://github.com/hyperme-sh/hypermesh-docs/issues/507) — docs name only the Postgres bus

**Gaps:** none.

**Done check:** contract tests: no Service Bus or Kafka setting in rendered configuration; each service publishes only through its outbox in the same transaction; the registry matches the published payloads. Scoped CI smoke: unit and contract CI green in events, payment, plane, aiuditor and infra. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 7: Organizations and tenants start from declared fixtures

**Outcome:** An operator starts production with the declared company and platform organizations, grants and tenants, and creation events are reliable.

1. `data` [FyberLabs/infra#882](https://github.com/FyberLabs/infra/issues/882) — closed: declared startup identity and fixtures
2. `data` [hyperme-sh/user-service#92](https://github.com/hyperme-sh/user-service/issues/92) — closed: person, organizations and memberships
3. `data` [hyperme-sh/auth-service#50](https://github.com/hyperme-sh/auth-service/issues/50) — closed: immutable Entra scope binding
4. `data` [hyperme-sh/acl-service#71](https://github.com/hyperme-sh/acl-service/issues/71) — closed: platform and organization grants
5. `config` [hyperme-sh/controlplane-keycloak#31](https://github.com/hyperme-sh/controlplane-keycloak/issues/31) — closed: broker and administrator configuration
6. `api` [hyperme-sh/spanopticon#72](https://github.com/hyperme-sh/spanopticon/issues/72) — closed: resumable startup reconciliation
7. `events` [hyperme-sh/controlplane-core#53](https://github.com/hyperme-sh/controlplane-core/issues/53) — tenant and user creation events in the same transaction
8. `events` [hyperme-sh/acl-service#74](https://github.com/hyperme-sh/acl-service/issues/74) — grant events in the same transaction
9. `nightly` [FyberLabs/infra#923](https://github.com/FyberLabs/infra/issues/923) — startup identity and linked-login browser flows in nightly

**Gaps:** none.

**Done check:** contract tests: repeated reconciliation changes nothing; no email-match elevation; tenant creation rolls back with its outbox row. Scoped CI smoke: core and acl-service unit and contract CI green. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 8: Renter sees quota and spends hours, tokens and purchases (accounting)

**Outcome:** A renter sees organization quotas and the lease, inference and marketplace purchase paths draw on neutral accounting.

1. `data` [hyperme-sh/plane#87](https://github.com/hyperme-sh/plane/issues/87) — fund and complete leases through neutral accounting
2. `api` [hyperme-sh/ai-service#22](https://github.com/hyperme-sh/ai-service/issues/22) — reserve inference quotas and record measured usage
3. `events` [hyperme-sh/ai-service#29](https://github.com/hyperme-sh/ai-service/issues/29) — outbox in the same transaction
4. `api` [hyperme-sh/marketplace-service#20](https://github.com/hyperme-sh/marketplace-service/issues/20) — purchase listings through scoped accounting entitlements
5. `events` [hyperme-sh/marketplace-service#27](https://github.com/hyperme-sh/marketplace-service/issues/27) — outbox in the same transaction
6. `api` [hyperme-sh/payments-access#23](https://github.com/hyperme-sh/payments-access/issues/23) — authorize content access from accounting references
7. `ui` [hyperme-sh/controlplane-portal#93](https://github.com/hyperme-sh/controlplane-portal/issues/93) — scoped quotas and capability-based hosted checkout
8. `nightly` [FyberLabs/infra#922](https://github.com/FyberLabs/infra/issues/922) — accounting and channel scenarios in nightly

**Gaps:** none. Closed predecessors: billing#21 and #25, events#42, payment#62.

**Done check:** contract tests: internal, none and HTTP accounting views; unauthorized direct navigation is refused; each purchase rolls back with its outbox row. Scoped CI smoke: unit and contract CI green in the listed repositories. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 9: Operator runs a sticky experiment

**Outcome:** An operator defines a tenant-scoped experiment and users keep their assignment across visits.

1. `data` [hyperme-sh/controlplane-core#49](https://github.com/hyperme-sh/controlplane-core/issues/49) — tenant-scoped signed experiment configuration (related; not in the original index)
2. `api` [FyberLabs/infra#845](https://github.com/FyberLabs/infra/issues/845) — tenant-scoped flag definitions with bounded staleness
3. `ui` [hyperme-sh/hypermesh#66](https://github.com/hyperme-sh/hypermesh/issues/66) — sticky experiments in hypermesh
4. `ui` [hyperme-sh/controlplane-portal#98](https://github.com/hyperme-sh/controlplane-portal/issues/98) — sticky experiments in the portal
5. `ui` [FyberLabs/s3r.ch#337](https://github.com/FyberLabs/s3r.ch/issues/337) — sticky experiments in s3r.ch
6. `nightly` [FyberLabs/infra#923](https://github.com/FyberLabs/infra/issues/923) — experiment browser flows in nightly

**Gaps:** none.

**Done check:** contract tests: assignment is stable per subject and tenant; stale configuration stays within the bound; no cross-tenant leak. Scoped CI smoke: unit and contract CI green in the listed repositories. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand.

#### Slice 10: Public container images and Apache repositories

**Outcome:** After accounting isolation, the remaining planned Apache repositories are ready to go public, and service container images can be published on channel or version tags. Publication itself is authorized separately and is tracked in [FyberLabs/infra#993](https://github.com/FyberLabs/infra/issues/993). hypermesh and hypermesh-docs stay private; public docs come later. Hosted payment and billing stay private.

1. `data` [hyperme-sh/product-template#23](https://github.com/hyperme-sh/product-template/issues/23) — closed earlier preparation; remaining publication is #993
2. `data` [hyperme-sh/turn#17](https://github.com/hyperme-sh/turn/issues/17) — independent container and repository readiness
3. `data` [hyperme-sh/oracles#30](https://github.com/hyperme-sh/oracles/issues/30) — independent container and repository readiness
4. `data` [hyperme-sh/verification#108](https://github.com/hyperme-sh/verification/issues/108) — independent container and repository readiness
5. `api` [hyperme-sh/plane#94](https://github.com/hyperme-sh/plane/issues/94) — after accounting adoption
6. `api` [hyperme-sh/ai-service#27](https://github.com/hyperme-sh/ai-service/issues/27) — after accounting adoption
7. `api` [hyperme-sh/marketplace-service#26](https://github.com/hyperme-sh/marketplace-service/issues/26) — after accounting adoption
8. `api` [hyperme-sh/payments-access#27](https://github.com/hyperme-sh/payments-access/issues/27) — closed earlier preparation; remaining publication is #993, after accounting isolation stays in place
9. `ui` [hyperme-sh/controlplane-portal#111](https://github.com/hyperme-sh/controlplane-portal/issues/111) — after accounting adoption

**Gaps:** none.

**Done check:** contract tests: the source and container image contain no private dependency, credential or hosted-only module. Scoped CI smoke: unit and contract CI green, and the container build passes, in each repository. Each owner issue closes on its own merged PR with green CI; the nightly scenario named here is registered, never started by hand. Visibility and registry changes wait for #993.

## v1 — Useful scheduling and managed fleets

Start with one durable queue and bounded reservation semantics. Fleet policy
and direct-provider access are separate slices; neither needs speculative resale.

| Work | Size / confidence | Owners and ordering | Completion and practicality |
|---|---|---|---|
| Scheduler queue (#475, #476) | L / medium | Scheduler service; orchestrator repo incubates **issue tracking** only until that repo exists | Exact-time, recurring and flexible windows; durable deduplication and cancellation. No host cron. Event triggers follow after these contracts. |
| Rule-set clients (#477) | M per client / high after queue | Conductor, Visor, **scheduler** (not orchestrator in v1) | Simple, assisted and expert policies map to the same schema. Price, placement and spend caps are enforced server-side. Organization approval thresholds are product policy, not GitHub review gates. |
| Future reservations (#479) | L / medium | Marketplace + payment-service + plane, after neutral accounting | At most one week ahead and one day of allocation. Confirm payment-method authorization duration before promising delayed capture. Payment success without capacity and capacity without payment require compensating actions. |
| Organization share/release (#480) | M / high after reservations | Marketplace + scheduler | Transfer only unused allocation within one organization. Preserve payer, host, window and priority; refund the original payment. No secondary market or pooled wallet. |
| Agent placement (# —) | M / medium | Orchestrator, Conductor; [orchestrator v1 design](design/orchestrator-v1-agent-routing.md) | Stateless `POST /v1/placements` capacity picker for remote agents: hosts, ACA Jobs, third-party adapters. No scheduler queue, pricing or metering in orchestrator. |
| Fleet class/network policies (#497) | L / medium; host adapter M each | Host, orchestrator (placement constraints), Conductor; [fleet design](design/fleet-management.md) | Jetson, Strix Halo and Mac are distinct. Advertise only measured compatible runtimes. Experimental clustering remains private and optional. |
| Direct external inference (#496) | M / medium | Conductor; [seller design](design/external-sellers.md) | Organization-owned credentials and direct provider billing. QuickSilver is inference, not GPU offers. Upstream terms and data handling remain provider-specific. |
| Companion nest (#363) | L / medium; UI M, isolated desktops L | [Visor #88](https://github.com/hyperme-sh/hypermesh-visor/issues/88); [nest design](design/companion-nest.md) | One default, up to four independent companions. Container desktops are an alternative. Shared desktop automation is not assumed safe. |
| Capability schema and simulation (#474) | M schema + L simulation / medium | Conductor, Visor, bench, infra; [capability design](design/capability-hosts.md) | Practical sim-first research. Keep physical interlocks independent of learned policy. No claims of token savings until measured. |
| Production canary/blue-green (release safety slice) | L / medium | PR #500 phase 2; infra, Spanopticon and app owners; [infra#949](https://github.com/FyberLabs/infra/issues/949) covers the s3r.ch Workers | Follow phase 1. Preserve single-writer data and sessions; automatic rollback is distinct from manual release authorization. Publishing the production static Worker by channel tag is v0 ([infra#957](https://github.com/FyberLabs/infra/issues/957)). |

The [scheduler design](scheduler-future-leases-roadmap-2026-11-10.md) owns detailed
queue, payment and sharing requirements. Its design-stage wording is superseded
by this version assignment, not by a claim of implementation. The queue remains
a separate service; incubating its issue in orchestrator does not move scheduling
policy into the orchestrator process.

### v1 vertical slices

The [Squad design](design/squad-agent-workers.md) tracks four linked
vertical slices in order: a task handoff between agents enrolled by a
user-owned squad, a shared model lease, a cloud coding worker, and a cloud
browser automation worker. Squads are owned by user SEA keys, with no pilot
configuration or seeded fixtures (decision 17).

#### Slice 11: Multi-plane association

**Outcome:** Two independently deployed planes join, and a renter on one plane leases a host that belongs to the other, with one lease writer.

1. `docs` [hyperme-sh/hypermesh-docs#516](https://github.com/hyperme-sh/hypermesh-docs/issues/516) — design note: multi-plane association and external leasing between independent planes
2. `data` [hyperme-sh/plane#103](https://github.com/hyperme-sh/plane/issues/103) — peer inventory and grants in Postgres
3. `config` [hyperme-sh/spanopticon#78](https://github.com/hyperme-sh/spanopticon/issues/78) — peer listener settings and key pins from the generator
4. `api` [hyperme-sh/plane#104](https://github.com/hyperme-sh/plane/issues/104) — handshake listener in the plane runtime and an operator view of peers
5. `api` [hyperme-sh/plane#105](https://github.com/hyperme-sh/plane/issues/105) — lease request from a granted peer, committed in the host plane's own transaction
6. `cli` [hyperme-sh/hypermesh-host#211](https://github.com/hyperme-sh/hypermesh-host/issues/211) — one host agent instance per plane

**Gaps:** the gateway needs no change in this slice. Tenant id, payment and renter identity are open questions in the design note. Same-transaction publishing depends on the v0 outbox work ([hypermesh-plane#101](https://github.com/hyperme-sh/plane/issues/101)).

**Done check:** contract tests: a peer without a live grant creates nothing; the lease and its outbox row commit together; a replayed request returns one lease. Scoped CI smoke: unit and contract CI green in plane, spanopticon and host. Each owner issue closes on its own merged PR with green CI; any nightly scenario named is registered in the nightly batch and never started by hand.

#### Slice 12: Portable contract and handoff

**Outcome:** A contract can be verified by another plane, and a lease moves between planes with exactly one writer.

1. `docs` [hyperme-sh/hypermesh-docs#517](https://github.com/hyperme-sh/hypermesh-docs/issues/517) — design note: portable signed contract and signed handoff between planes
2. `api` [hyperme-sh/hypermesh-contract-authority#7](https://github.com/hyperme-sh/hypermesh-contract-authority/issues/7) — canonical signed self-use contract and verification
3. `api` [hyperme-sh/aiuditor#85](https://github.com/hyperme-sh/aiuditor/issues/85) — signed paid contract and binding of an imported contract
4. `api` [hyperme-sh/plane#106](https://github.com/hyperme-sh/plane/issues/106) — lease handoff with the losing plane stopping first

**Gaps:** the failure window between the two commits, money after a move and the revoked set are open questions in the design note. The handoff depends on slice 11's peer grants, and the signing issue depends on the contract authority's PostgreSQL database in v0 slice 5 ([hypermesh-contract-authority#6](https://github.com/hyperme-sh/hypermesh-contract-authority/issues/6)).

**Done check:** contract tests: a verifier with only the public key accepts a signed contract and rejects a tampered one; the package cannot be sent before the handed-off commit; a replayed package creates one lease. Scoped CI smoke: unit and contract CI green in contract-authority, aiuditor and plane. Each owner issue closes on its own merged PR with green CI; any nightly scenario named is registered in the nightly batch and never started by hand.

#### Slice 13: Settlement meters

**Outcome:** Digest meters are recorded once and settled only when the contract names them, and a private plane exports a redacted status digest.

1. `docs` [hyperme-sh/hypermesh-docs#518](https://github.com/hyperme-sh/hypermesh-docs/issues/518) — design merged in [Docs #541](https://github.com/hyperme-sh/hypermesh-docs/pull/541)
2. `data` [hyperme-sh/plane#107](https://github.com/hyperme-sh/plane/issues/107) — per-lease readings merged in [Plane #142](https://github.com/hyperme-sh/plane/pull/142)
3. `api` [hyperme-sh/payment-service#74](https://github.com/hyperme-sh/payment-service/issues/74) — implemented in [Payment #110](https://github.com/hyperme-sh/payment-service/pull/110): declared counts and local prepaid allocation
4. `events` [hyperme-sh/plane#108](https://github.com/hyperme-sh/plane/issues/108) — [Plane #143](https://github.com/hyperme-sh/plane/pull/143) implements authenticated readings and durable forwarding
5. `api` [hyperme-sh/gateway#57](https://github.com/hyperme-sh/gateway/issues/57) — [Gateway #68](https://github.com/hyperme-sh/gateway/pull/68) implements durable counts; [Plane #144](https://github.com/hyperme-sh/plane/pull/144) coordinates pre-work batch admission, selection and pre-close drain
6. `api` [hyperme-sh/payment-service#112](https://github.com/hyperme-sh/payment-service/issues/112) — [Payment #113](https://github.com/hyperme-sh/payment-service/pull/113) implements atomic host obligations; v1 [M]
7. `api` [Plane #150](https://github.com/hyperme-sh/plane/issues/150) — v1 [L]: implemented in [Plane #152](https://github.com/hyperme-sh/plane/pull/152); verifier contract and durable execution authority
8. `api` [Host #216](https://github.com/hyperme-sh/hypermesh-host/issues/216) — v1 [L]: measured runtime counts and journal
9. `api` [Gateway #70](https://github.com/hyperme-sh/gateway/issues/70) — v1 [L]: verified runtime count consumption
10. `api` [Plane #168](https://github.com/hyperme-sh/plane/issues/168) — v1 [M]: historical lookup and exact anchored recovery in [Plane #169](https://github.com/hyperme-sh/plane/pull/169)
11. `api` [Host #219](https://github.com/hyperme-sh/hypermesh-host/issues/219) — v1 [M]: scoped historical channels in [Host #220](https://github.com/hyperme-sh/hypermesh-host/pull/220)
12. `api` [Gateway #69](https://github.com/hyperme-sh/gateway/issues/69) — v1 [M]: verified journal recovery and atomic queue repair in [Gateway #76](https://github.com/hyperme-sh/gateway/pull/76)
13. `config` [Infra #1638](https://github.com/FyberLabs/infra/issues/1638) — v1 [L]: disabled verifier/issuer software preparation in [Infra #1749](https://github.com/FyberLabs/infra/pull/1749)
14. `config` [Infra #1748](https://github.com/FyberLabs/infra/issues/1748) — v1 [L]: AMD Linux fixture, owner deployment and physical qualification before activation
15. `api` [Plane #109](https://github.com/hyperme-sh/plane/issues/109) — redacted status export after Plane #103/#104, Spanopticon #78, User #108 and Events #54 in [Plane #173](https://github.com/hyperme-sh/plane/pull/173)

**Design:** [Settlement meters](design/settlement-meters.md) defines counts and the owner-selected pricing: existing per-1,000-token rates, prompt counts record-only, unchanged token failure refunds. Plane #107 and Payment #74 provide the owner storage and prepaid allocation. Plane #143 freezes confirmed terms and price, registers them with Payment, forwards counts, and drains pending readings before settlement. Events #50 provides the count-only notification; Payment #111 preserves generic accounting capability behavior. Gateway #68 supplies count production and registers batch IDs before host work. Plane #144 admits those IDs under the current signed ticket, requires current ticket/assignment authority for first quantities and permits only exact stored quantities to replay after expiry/revocation, and coordinates pre-close draining. Security revocation is independent of metering. Payment #113 derives host obligations from committed allocations and frozen recipient/fee terms. The owner selected processed input plus accepted output, including hidden tokens once; cache hits and rejected speculative tokens are record-only. [Plane #152](https://github.com/hyperme-sh/plane/pull/152) merged the owner contract with complete code/security reviews and green CI. Plane #150 and Host #216 establish trusted runtime counting before Gateway #70 verification and #69 recovery; see [the design](design/trusted-runtime-metering.md). Gateway #70 verified consumption and #69 recovery are implemented in PRs #75 and #76 after Plane #168 / Host #219. Keep digest rollout default-off pending Infra #1748 server configuration and physical qualification; Plane must not compute time-based host payouts for digest leases. The owner selected tenant active operator bans via User service on every authorized read. Plane #109 depends on slice 11's peer inventory/runtime plus User #108 and Events #54; see the private status dependency chain in the design.

**Done check:** contract tests: a repeated batch id stores one reading; a meter the contract does not name is refused; the status digest schema has no host, lease or prompt fields. Scoped CI smoke: unit and contract CI green in plane, payment-service and gateway. Each owner issue closes on its own merged PR with green CI; any nightly scenario named is registered in the nightly batch and never started by hand.

#### Slice 14: Release safety (canary and rollback)

**Outcome:** A release reaches a small share of traffic first and rolls back without data loss.

The existing canary system stays in use and is fixed rather than replaced ([decision 13](decisions/2026-11-27-v0-design-locks.md#13-keep-and-fix-the-canary-system)). Fixes remove PostgreSQL connection reservations and undeclared rollout fixtures and dependencies.

1. `data` [hyperme-sh/spanopticon#68](https://github.com/hyperme-sh/spanopticon/issues/68) — revision traffic and one rollout for both tenants (no expand/contract before v1)
2. `config` [FyberLabs/infra#886](https://github.com/FyberLabs/infra/issues/886) — daily patch tags for static sites and s3r.ch
3. `config` [FyberLabs/infra#846](https://github.com/FyberLabs/infra/issues/846) — s3r.ch canary and blue/green on App Service slots
4. `config` [FyberLabs/infra#949](https://github.com/FyberLabs/infra/issues/949) — the s3r.ch Workers in canary and rollback (the production static Worker tag publish is the v0 issue infra#957)
5. `ui` [hyperme-sh/hypermesh#67](https://github.com/hyperme-sh/hypermesh/issues/67), [hyperme-sh/hypermesh-cli#21](https://github.com/hyperme-sh/hypermesh-cli/issues/21), [hyperme-sh/hypermesh-visor#115](https://github.com/hyperme-sh/hypermesh-visor/issues/115) — version-tagged crash reports for canary attribution
6. `ops` [FyberLabs/infra#366](https://github.com/FyberLabs/infra/issues/366) — fleet rollout of merge-to-test and tagged production releases

**Gaps:** none new.

**Done check:** contract tests that traffic splits and rollback keep a single data writer and valid sessions, and that the Workers and App Service origins move together; scoped CI smoke in infra and spanopticon. Each owner issue closes on its own merged PR with green CI; any nightly scenario named is registered in the nightly batch and never started by hand.

#### Slice 15: Scheduled leases

**Outcome:** A renter books a lease for a future window and may share or release unused time inside an organization.

1. `data` [hyperme-sh/orchestrator#23](https://github.com/hyperme-sh/orchestrator/issues/23) — scheduler queue
2. `api` [hyperme-sh/orchestrator#24](https://github.com/hyperme-sh/orchestrator/issues/24) — scheduler rules and clients
3. `api` [hyperme-sh/marketplace-service#24](https://github.com/hyperme-sh/marketplace-service/issues/24) — future reservation entitlement and payment authorization
4. `api` [hyperme-sh/marketplace-service#25](https://github.com/hyperme-sh/marketplace-service/issues/25) — share or release unused allocation

**Gaps:** the roadmap names payment-service and plane work for future reservations (authorization duration, compensating actions) and no issue exists for either yet.

**Done check:** contract tests for exact-time, recurring and flexible windows, durable deduplication and cancellation; scoped CI smoke in orchestrator and marketplace. Each owner issue closes on its own merged PR with green CI; any nightly scenario named is registered in the nightly batch and never started by hand.

#### Slice 16: Managed fleets

**Outcome:** An operator sets placement and drain policy per fleet class.

1. `data` [hyperme-sh/hypermesh-host#208](https://github.com/hyperme-sh/hypermesh-host/issues/208) — per-class capability and drain/update/remove contracts
2. `api` [hyperme-sh/orchestrator#26](https://github.com/hyperme-sh/orchestrator/issues/26) — placement policy
3. `api` [hyperme-sh/conductor#49](https://github.com/hyperme-sh/conductor/issues/49) — routing from capability and data-policy contracts
4. `api` [hyperme-sh/conductor#50](https://github.com/hyperme-sh/conductor/issues/50) — direct-provider contract assessment

**Gaps:** no portal or Visor layer is filed for fleet policy.

**Done check:** contract tests that a class advertises only measured runtimes and that drain and removal keep running leases intact; scoped CI smoke in host, orchestrator and conductor. Each owner issue closes on its own merged PR with green CI; any nightly scenario named is registered in the nightly batch and never started by hand.

#### Slice 17: Capability hosts (simulation first)

**Outcome:** A capability host is specified and evaluated in simulation before any hardware.

1. `data` [hyperme-sh/hypermesh-bench#19](https://github.com/hyperme-sh/hypermesh-bench/issues/19) — harness and simulation fixture
2. `api` [hyperme-sh/conductor#51](https://github.com/hyperme-sh/conductor/issues/51) — scoped noun/verb notes

**Gaps:** none.

**Done check:** contract tests on the fixed harness; scoped CI smoke in bench and conductor. Each owner issue closes on its own merged PR with green CI; any nightly scenario named is registered in the nightly batch and never started by hand.

## v2 — Expand only after the supporting research

| Work | Size / confidence | Owner | Research and decision |
|---|---|---|---|
| Seller-backed GPU supply (#496) | L per seller / low | Host, marketplace, orchestrator | Start with Salad/Vast operator-owned capacity. Compare total cost, interruptions, startup time, licensing and seller obligations. Resale requires a separately reviewed commercial design. |
| Event-driven scheduling | M / medium | Scheduler | Define event identity, replay cursor, rate limits and loop prevention before enabling triggers. |
| Cheap-capacity sniping (#481) | L / low | Scheduler + marketplace | Off by default. Publish market-stability metrics and thresholds, then evaluate fairness, host floors/opt-out, caps, kill switches and non-preemptible commitments. Version assignment does not enable it. |
| Latency location hypotheses (#361) | M research + L service / low | Bench, infra, host, plane, verification; [latency design](design/latency-location.md) | Continue only if calibrated regions outperform IP hints with measured false-confidence bounds. Never use latency for tax, residence or payout eligibility. |
| Capability skill compilation and offline proposals (#474) | L / low | Conductor + bench + Visor | Compare task success, token use, latency and safety refusals against the fixed harness. Apply reviewed note diffs; learned proposals cannot raise physical limits. |
| Low-risk physical capability pilot | XL / low | Host + Visor + infra | Separate hardware choice, simulation-to-hardware drift study and deterministic safety envelope. No general robot rental commitment. |
| Platform additions (#498) | M research; implementation sizes below | Existing API/service owners | Pick demand-backed slices; a provider status component is not a product requirement. |

## Platform gaps and external decisions

The following are planning candidates from #498, not statements that those APIs
exist in Hypermesh. Research must produce an owning contract and bounded issue
before an implementation promise.

| Candidate | Target / size | Practicality and research | Intended owner |
|---|---|---|---|
| Batch/async | v1 queue, v2 public API / L | Reuse scheduler cancellation, expiry and accounting; choose input/result storage and limits | Scheduler + ai-service |
| Realtime/audio/voice | v2 research M; product XL | Measure streaming latency, reconnect, session cost and consent; telephony deferred | Conductor + gateway |
| Files | v1 design M; v2 implementation L | Define upload grants, expiry, deletion, tenant quotas and run attachment without prompt-journal bytes | Existing vault/storage owners + ai-service |
| Embeddings/images/video | v2 / M per adapter; video L | Capability discovery and usage units first; benchmark hardware and model rights | Conductor + model service + bench |
| Fine-tuning/evals | v2 research M; tuning XL | Evals can reuse bench; renter training is a separate storage/compute product | Bench + model service |
| Responses/coding surfaces | v1 adapter M; v2 durable API L | Preserve tool-call identity, cancellation and replay; don't duplicate Conductor | Conductor + ai-service |
| Prompt cache visibility | v1 / M | Report upstream cache fields when present; unknown is not zero. Evaluate prefix affinity without crossing tenant boundaries | Conductor |
| Usage APIs/rate tiers | v0 accounting; v1 tiers / M | Integer quantities and tenant limits; billing stays behind accounting | Accounting + gateway + portal |
| Data modes/regions | v1 design M; v2 enforcement L | Trace storage, logs, backups and upstream retention before claiming zero retention | AIuditor + storage + provider adapters |
| Callable moderation | v2 research S; adapter M | Validate customer demand and reuse AIuditor policy/version semantics | AIuditor |
| Console/connectors | v1 / M per integration | Extend portal and existing connector contracts; no parallel console | Portal + Visor |

#499 is a business/research decision, not a seller implementation commitment.
The [Grok startup terms](https://x.ai/legal/startup-program-terms), checked
2026-11-12, limit credits to own business use and exclude resale; the default
expiry is six months unless the approval says otherwise. The
[partner page](https://x.ai/partners) distinguishes marketplace plugins from
AI-platform/reseller relationships. Practical v1 option: assess own-use credits
and a connector (S research, M connector). Grok resale and commercial weight
hosting remain v2 research (M), pending the relevant written terms and license
analysis. No application or contract is authorized by this document.

The account owner records Stripe onramp, stablecoin payment and USDC payout access outcomes (#129). These are post-v0 items; v0 uses USD checkout and USD payouts only.
Counsel/tax advisers answer the existing flow-specific questions (#205), including
seller status, money transmission, tax registration and reporting. These are
external decisions with unknown duration, not engineering XS tasks. Preparing
their briefs is v0/S. The stablecoin renter payment method, the onramp and optional
USDC payout work are post-v0 (v1/L) after access and contract compatibility are
known. Closing the docs meta issue means the decision is
tracked here, not that advice or provider permission has been received.

Detailed unresolved questions and decision owners are in the
[external decision register](external-decision-register.md).

## Implementation index

The companion implementation index links owner issues, sizes and dependencies.
Existing owner issues are reused; new ones describe planned work and do not
authorize deployment, paid provider calls, repository publication or tag changes.

See [implementation assignments](implementation-assignments.md).

## Trusted runtime digest accounting prerequisite

The owner selected actual runtime work including hidden tokens. See
[the design](design/trusted-runtime-metering.md). Dependency order is
[Plane #150](https://github.com/hyperme-sh/plane/issues/150) (v1 L),
[Host #216](https://github.com/hyperme-sh/hypermesh-host/issues/216) (v1 L),
[Gateway #70](https://github.com/hyperme-sh/gateway/issues/70) (v1 L),
then [Gateway #69](https://github.com/hyperme-sh/gateway/issues/69)
(v1 M). This supersedes the earlier recovery-before-verification sequence.
Both Gateway implementations have merged in PRs #75 and #76; their issues are
closed. Digest rollout stays disabled pending Infra #1748 qualification.

Disabled trusted-runtime software preparation is tracked in [Infra #1638](https://github.com/FyberLabs/infra/issues/1638)
(v1, L), after the merged Plane, Host and Gateway contracts.
[Infra #1748](https://github.com/FyberLabs/infra/issues/1748) owns deployed issuer/profile
configuration, current vendor policy and scheduled physical qualification.
Digest rollout remains disabled pending Infra #1748 server configuration and physical qualification.


Trusted meter progress: Plane #150/#153/#157/#159 are merged. [Host #217](https://github.com/hyperme-sh/hypermesh-host/pull/217)
merged Host #216's measured CPU guest, immutable workload, protected grants,
signed history, authenticated API and explicit launch path. Host #216 is closed. [Plane #166](https://github.com/hyperme-sh/plane/pull/166)
completes [Plane #161](https://github.com/hyperme-sh/plane/issues/161) (v1, M):
partitioned request history, bounded active admission, durable dispute archives
and signed retirement proofs. Archived disputes remain pending and cannot settle
or resume execution. Gateway #70 implements verified runtime consumption,
key-bound TLS and authenticated owner relay. Plane #168 adds historical owner access through [Plane #169](https://github.com/hyperme-sh/plane/pull/169).
[Host #219](https://github.com/hyperme-sh/hypermesh-host/issues/219) enforces historical status/retirement channels through
[Host #220](https://github.com/hyperme-sh/hypermesh-host/pull/220), before Gateway #69 recovery in [Gateway #76](https://github.com/hyperme-sh/gateway/pull/76); Infra #1748 owns profile admission and scheduled platform
qualification. Digest billing stays disabled. See [the implementation contract](design/trusted-runtime-metering.md#host-implementation-progress).


Trusted-meter preparation update: [Infra #1749](https://github.com/FyberLabs/infra/pull/1749)
implements #1638's disabled software scope: immutable verifier candidate build,
independent owner issuer, bounded Gateway client, forced-command wrapper and
candidate service configuration. The owner has AMD servers but Linux is not ready;
[Infra #1748](https://github.com/FyberLabs/infra/issues/1748) carries server setup,
deployment/credentials, protected-time and workload qualification, and actual
owner/hardware case registration in the central scheduled batch. Unit reports and
mocked vendor checks do not establish hardware qualification. No qualified profile
or fixture is invented; the renderer refuses activation and no hardware adapter is
represented as passing. Digest billing remains disabled until #1748 qualification
is complete. Approved billing and moving TEST channels are unchanged.
