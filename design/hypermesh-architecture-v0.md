# Hypermesh architecture v0: services, layers, data flow and fragility

Status: draft for review. Design record, not a requirement.
Date: 2026-11-12
Updated: 2026-12-11 (2026-12-10 production architecture lock; see [decisions](../decisions/), which win over this file)
Owner: Fyber Labs
Placement: `design/hypermesh-architecture-v0.md` in `hyperme-sh/hypermesh-docs` (next to `design/tenant-ai-runtime-v0.md`, the other `-v0` design file).
Parent: [roadmap.md](../roadmap.md), [open-services.md](../open-services.md), [customer-interfaces.md](../customer-interfaces.md), [prod-infra-buildout-roadmap-2026-11-05.md](../prod-infra-buildout-roadmap-2026-11-05.md), [versioned-roadmap.md](../versioned-roadmap.md)
Does not replace: those files. Where this file and a source repository disagree, the repository wins and the drift is listed in section 9.

## 0. Purpose, method and how to read this

This file draws what the code and configuration do today, then uses the drawings to find fragile services, duplicated responsibilities and weak layers.

Rules used while drawing:

- Every box and arrow traces to a row in the findings table (section 10). A row names the path and quotes a short snippet. The `Type` column says whether the source is `code`, `config` (Terraform, Compose, workflow), `README` (a service's own README or design doc) or `issue` (an issue or pull request body).
- Where a doc says one thing and the code another, the drawing shows the code and the drift is flagged (section 9).
- Dashed boxes and the word `Proposed` mark target-only items. Nothing target-only is drawn solid.
- `FyberLabs/panopticon` is archived (retired 2026-11-05) and is not drawn as a current service. Live things that still depend on it are flagged as fragile.
- Findings already filed against s3r.ch and SociACL are linked, not redone: [s3r.ch #275](https://github.com/FyberLabs/s3r.ch/issues/275) to [#281](https://github.com/FyberLabs/s3r.ch/issues/281), [SociACL #156](https://github.com/FyberLabs/SociACL/issues/156) and [infra #741](https://github.com/FyberLabs/infra/issues/741).

Section 13 draws planned work that the design pages and issues describe and the code does not have yet. Coverage is uneven and the depth of each repository is in section 11. Read the gaps there before relying on a row.

### Decisions applied to this file (2026-12-10)

The [locked Fyber production architecture of 2026-12-10](../decisions/2026-12-10-production-architecture.md) applies to production topology and wins where this file still describes an older scaffold. In short: stateless owner HTTP services (including Keycloak with `KC_CACHE=ispn` + `JDBC_PING` and AIuditor) run on **ACA Consumption** in a **VNet-internal** `cae-pano-prod-owners` environment (internal app ingress for east-west; **external app ingress on the internal environment** for VNet callers such as Edge HAProxy and gateway), with tag-only `image:vX.Y.Z` rollouts; **HAProxy**, **coturn**, and **gateway** share the **Edge scaling unit** (`B2s_v2` + `0→N` `D4s` VMSS, Standard LB, wgctrl, probes and rollout alert suppression); public HTTPS on 443 is limited to the listed marketing sites plus `auth`, `portal`, and `gateway.hyperme.sh`; host/conductor transport is **UDP 51820** through the LB with **HTTPS/WebSocket WG fallback on 443**; coturn uses the locked STUN/TURN/TURNS/relay port surface including HAProxy 443 SNI passthrough.

The [v0 design locks of 2026-11-27](../decisions/2026-11-27-v0-design-locks.md) still apply elsewhere. In short: payments are fiat only through Stripe Checkout and Connect; PostgreSQL only, no Redis; no SIWE payout-wallet binding; one auth session store issuing tenant-session JWTs with a purpose claim; the owners Postgres server is sized or pooled, with no connection reservations; `acrfybercg47` is the only registry; the gateway is N stateless replicas with pause and drain state in plane Postgres; no gateway history or training databases before v1; no internal pause or host hold; one `controlplane-accounting` package in its own repo; no payment payout planner; the canary system stays and is fixed. Container deploys are decoupled from Terraform and Ansible, infrastructure ships first in a form harmless to current prod, and services deploy by version or minor tag.

### Decisions applied to this file (2026-11-12)

1. **PostgreSQL only.** The direction is to drop Kafka, keep all data in PostgreSQL and plan for scale later. PostgreSQL is the single datastore for all service data and for events (a per-service owner outbox, decision 5). Kafka and Azure Service Bus are not in any target diagram. Where config or code still has them, the file shows current drift to remove, not an option. See section 5 and the Scale later note in 5.3.
2. **TLS edge.** HAProxy is the TLS edge for TEST and any standard Compose or Helm deployment. Cloudflare is the public edge for Fyber production. On production, Edge HAProxy on the unified Edge scaling unit terminates origin TLS behind Cloudflare for `auth.hyperme.sh`, `portal.hyperme.sh`, and `gateway.hyperme.sh`; marketing sites use App Service (or equivalent) origins. Owner HTTP services on internal ACA do not terminate public TLS. Services behind HAProxy get plain internal transport, or mTLS where a link needs it. HAProxy owns the forwarded-header normalization that services trust in standard deployments. coturn remains a named TLS exception for TURN/TURNS. See section 3.1, section 6, and [2026-12-10 production architecture](../decisions/2026-12-10-production-architecture.md).

3. **Redis is no longer a named exception (decision 2026-11-14, replaces the 2026-11-12 Redis exception).** The direction is one geo-redundant PostgreSQL that handles every data need. SIWE challenges live in the Auth service's own Postgres ([auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59)) and payout-address challenges in the Payment service's own Postgres ([payment-service#97](https://github.com/hyperme-sh/payment-service/issues/97)). Redis is dropped from production and can come back later if a real need appears. The remaining named exceptions to Postgres only are VictoriaMetrics and VictoriaLogs, which run on one small VM with a locally redundant disk and retention settings (no telemetry in Postgres; crash data goes through GlitchTip on Postgres, [infra#1069](https://github.com/FyberLabs/infra/issues/1069), [infra#1316](https://github.com/FyberLabs/infra/issues/1316)), and coturn (item 4). Where config or code still has Redis, the file shows drift to remove.
4. **coturn is a named exception to the TLS-edge rule (decision 2026-11-12, exception).** coturn terminates its own TLS and is exposed directly, because TURN is not HTTP. It sits behind protective firewalls: an NSG and host firewall that allow only the TURN, TURNS and relay port ranges, no management or admin port public, rate and allocation limits, and short-lived credentials from the allocate service. A follow-up hardens the firewalls (section 12, item 7).

The two remaining exceptions (VictoriaMetrics with VictoriaLogs, and coturn) are listed in section 9.2 and are not drift. Everything else in decisions 1 and 2 is newer than some source docs, so the drift register (section 9) lists every place a source still says otherwise.

5. **Event shape: Option B (decision 2026-11-12).** Each service writes events to its own owner outbox in its own schema or database, in the same transaction as its state change. An authenticated HTTP relay delivers them to the consumer's event_inbox, which dedupes by event id. The shared `controlplane_events` log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). Any code, README or registry text that still treats the shared log as the production path is drift to remove (D28). See section 5 and section 5.4.
6. **Money and lease-contract state are committed in ACID Postgres transactions (decision 2026-11-12).** Payment state and lease-contract confirmation are committed only inside one Postgres transaction in the owning service. Events are derivative facts emitted from those commits through the outbox. No financial state may depend on an event log or on lower-guarantee messaging. Any code path that derives money state from an event is rated High (H8, H9; D29). See section 4.2, section 4.3 and section 5.
7. **v0 renter checkout is USD only through Stripe (decision 2026-11-12).** v0 has USD checkout through Stripe and USD Connect payouts to hosts. The stablecoin renter payment method has been out of v0 for about two months. Stablecoin and onramp code or docs are drift (D30, M15).
8. **Production profile choices (decision 2026-11-12).** Prod uses PostgreSQL Flexible Server with one database per service (F93, F94). Services deploy by channel or version tags, never by digest (D23). SIWE login stays required for s3r.ch. Cloudflare stays the edge in front of Azure compute. Azure compute does not migrate to Workers. s3r.ch runs four Cloudflare Workers (pages and peer, prod and test) and they stay. The remaining gap is deploy policy: Worker canary and rollback, and moving prod static Worker publishing onto channel tags (F153, M16, [infra #949](https://github.com/FyberLabs/infra/issues/949)).

Short version of what the drawings show:

1. Hypermesh is a TEST-only deployment today. The one production control-plane resource group is an empty scaffold ([F17](#10-findings-table), [F41](#10-findings-table)).
2. TEST is one Ubuntu VM running a Compose stack that is still pulled from the archived panopticon repo ([F32](#10-findings-table), [F33](#10-findings-table)).
3. The target is PostgreSQL only, for data and events, with a per-service owner outbox plus an HTTP relay (Option B). Config and code still carry Kafka on TEST and Service Bus in the infra scaffold and in payment-service. That is drift to remove, and the event registry and READMEs must converge on the owner outbox contract ([F83](#10-findings-table) to [F87](#10-findings-table), [F62](#10-findings-table)).
4. Three secrets let one component mint trust for another (the legacy shared ticket key, gateway WireGuard private key, API-key exchange secret). Decision 16 makes tickets Ed25519 only; removing the legacy key from code is open work. See section 8.
5. The data-plane gateway carries policy, safety, verbs and account-closure code that belongs in control-plane services ([F59](#10-findings-table)).
6. PostgreSQL is now the concentration point: one instance on TEST, one shared Compose Postgres with a schema per service, a data disk that is rebuilt blank, no VM backup vault, and no production Postgres deployed (section 8, H7).
7. TLS is terminated in more places than the decided edge. HAProxy (TEST, standard) and Cloudflare (Fyber prod) are the intended terminators, and coturn is the one named exception. Per-service TLS, App Service on TEST and a second HAProxy generation are drift (section 3.1). The coturn exception has firewall hardening gaps (M14).
8. Money and lease-contract state must be committed in ACID Postgres transactions, with events only derivative. Two paths derive state from an event today (payout obligations from the plane outcome event, lease confirmation from `payment.succeeded`), so both are High (H8, H9). v0 checkout is USD only, so the stablecoin and onramp code and docs are drift (M15).
9. Release selection disagrees across sources. The production roadmap says a production release selects an image by immutable digest. The owner rules, the staged promotion design and the infra daily-tag issue say running services follow version or minor channel tags, and a digest only verifies what a tag resolved to (D23, section 6).

## 1. System context

Actors, external systems and the Hypermesh services they touch. Solid boxes exist as repositories with code. The dashed box is Proposed.

```mermaid
flowchart LR
  renter["Renter<br/>person who rents a lease"]
  agent["Agent / AI client<br/>org API key, purpose renter or service"]
  hostowner["Host owner<br/>enrolls a box, earns payouts"]
  operator["Operator / support<br/>Fyber staff"]
  s3user["s3r.ch user<br/>browser, SEA key, SIWE wallet"]

  subgraph HM["Hypermesh services (github.com/hyperme-sh)"]
    direction TB
    portal["controlplane-portal<br/>Next.js console"]
    clients["hypermesh-cli, visor, conductor<br/>local clients"]
    edge["controlplane-edge<br/>control-plane front door"]
    gw["hypermesh-gateway<br/>data-plane chat door"]
    plane["hypermesh-service<br/>(repo hypermesh-plane)<br/>leases, hosts, tickets"]
    ident["auth, user, api-keys, acl services<br/>identity and access"]
    kc["Keycloak<br/>realm from controlplane-keycloak"]
    pay["payment-service<br/>checkout, payouts"]
    price["hypermesh-pricing<br/>stateless clearing"]
    aiu["aiuditor<br/>policy, approvals, contracts"]
    cat["turn, oracles, payments-access<br/>s3r.ch catalog services"]
    ev["events: per-service outbox, authenticated HTTP relay, event_inbox<br/>shared log retired, docs 510"]
    acct["controlplane-accounting<br/>Proposed"]
  end

  hap["HAProxy<br/>TLS edge for TEST and standard Compose or Helm"]

  hostbox["Host box<br/>hypermesh-agent plus WireGuard"]
  s3["s3r.ch app and Gun peer<br/>FyberLabs/s3r.ch"]
  soci["SociACL crate<br/>FyberLabs/SociACL"]

  subgraph EXT["External"]
    stripe["Stripe<br/>USD checkout, Connect payouts<br/>stablecoin and onramp: out of v0"]
    cf["Cloudflare<br/>edge in front of Azure compute<br/>s3r.ch Workers stay: pages and peer, prod and test<br/>Azure compute does not migrate"]
    azure["Azure<br/>VM, App Service, ACR, Storage"]
    kv["Key Vault<br/>shared vault"]
    gh["GitHub<br/>repos, Actions, GHCR"]
  end

  renter --> portal
  renter --> clients
  agent -->|"API key"| edge
  agent -->|"API key plus ticket"| gw
  clients --> edge
  clients --> gw
  portal --> edge
  operator --> portal
  hostowner --> portal
  hostowner --> hostbox
  hostbox -->|"hm_dev_ over HTTPS"| edge
  gw <-->|"WireGuard UDP 51820"| hostbox
  edge --> ident
  edge --> plane
  edge --> pay
  ident --> kc
  plane --> pay
  plane --> price
  plane --> aiu
  plane --> ev
  pay --> ev
  gw -->|"pull tickets, post usage"| plane
  pay --> stripe
  s3user --> s3
  s3 -->|"API key, purpose service"| cat
  s3 -.->|"light Check contract"| soci
  cat --> edge
  hap --> edge
  hap --> gw
  cf -->|"Fyber prod only"| s3
  azure --- kv
  gh -->|"CI, images"| azure
  acct -.-> pay

  classDef proposed stroke-dasharray: 5 5,stroke:#888,fill:#f7f7f7
  class acct proposed
```

Sources: F01, F03, F04, F28, F29, F46, F62 (section 10). Notes:

- The chat path never goes through `controlplane-edge`. The edge README says the reverse proxy has no route to the gateway, so a paid ticket keeps working while the control plane is down (F03).
- `hypermesh-service` is the plane's runtime name. Its repository is `hyperme-sh/hypermesh-plane` (F72).
- Two edge profiles exist (decision 2026-11-12). HAProxy is the TLS edge for TEST and standard Compose or Helm deployments. Cloudflare is the edge for Fyber's own production only. s3r.ch prod is the one live Cloudflare-fronted app in the files read (F103).
- `controlplane-accounting` is a proposed package. Its event types are registered as `reserved` and no repository exists (F62).

## 2. Container and service map

### 2.1 Where each thing runs

Three live runtime shapes exist today, plus one empty production scaffold. A fourth shape, the disposable owner Compose fixture, is the closest picture of the target service split.

```mermaid
flowchart TB
  subgraph TESTVM["TEST plane: one Ubuntu 24.04 VM, rg-pano-test (Compose)"]
    direction TB
    ha["HAProxy TLS edge: 80, 443<br/>terminates TLS for api, chat, auth<br/>services behind it get plain HTTP on loopback"]
    cot["coturn container<br/>terminates its own TURNS TLS, exposed directly<br/>NAMED EXCEPTION, firewalled"]
    kcx["Keycloak :8081 loopback"]
    stack["21-container stack from the panopticon compose<br/>edge, plane :8010, gateway (published 127.0.0.1:8011),<br/>payment, auth, user, api-keys, acl and others (full list not read)"]
    pgx["PostgreSQL on the VM: single instance<br/>data disk /opt/panopticon, no VM backup vault"]
    kfk["Kafka kafka:19092<br/>DRIFT: remove, events go to Postgres"]
    rds["Redis (SIWE challenges, TEST stack)<br/>DRIFT: remove, challenges move to the Auth Postgres"]
    wgx["WireGuard UDP 51820 (gateway container, NET_ADMIN)"]
    ha --> stack
    stack --> pgx
    stack -.->|"remove"| kfk
    stack -.->|"remove"| rds
    kcx --- stack
  end

  subgraph APPSVC["Azure App Service (Linux containers)"]
    direction TB
    portal["portal.test.hyperme.sh<br/>Next console, single-worker B1<br/>DRIFT: App Service TLS, DNS-only, outside HAProxy"]
    site["hyperme.sh marketing site<br/>shared S1 plan"]
    s3prod["s3r.ch prod web app B1<br/>Next.js plus Gun"]
    s3peer["s3r.ch peer app<br/>separate Gun peer, behind Cloudflare"]
  end

  subgraph S3VM["s3r.ch TURN VM"]
    s3turn["coturn on its own VM and NSG<br/>3478, 443, 80 certbot only, relay UDP range<br/>NAMED EXCEPTION: own TLS, default-deny NSG"]
  end

  subgraph OWNER["Owner Compose fixture (disposable, internal network, no published ports)<br/>DRIFT: each service serves its own TLS"]
    direction TB
    ou["user"]
    oa["auth"]
    op["payment"]
    opl["plane (hypermesh_service.app)"]
    oev["events inbox (http_inbox)"]
    orp["relay-plane, relay-payment"]
    ost["settlement sample"]
    opg["one Postgres 16, per-service roles and schemas"]
    orp --> oev
    ou --- opg
    oa --- opg
    op --- opg
    opl --- opg
    oev --- opg
  end

  subgraph HOSTS["Host boxes (Jetson, Mac, AMD)"]
    ag["hypermesh-agent systemd<br/>state dir: device.json, sell.json, WG key"]
    lc["lease container<br/>read-only, cap-drop ALL, internal Docker network"]
    ag --> lc
  end

  subgraph PRODSC["Production scaffold (nothing deployed on it)"]
    direction TB
    aca["Container Apps environment<br/>Consumption, no apps"]
    sb["Service Bus Standard<br/>topic controlplane.events.v1, one subscription<br/>DRIFT: remove"]
    pgf["PostgreSQL Flexible Server<br/>count 0 (off)<br/>GAP: the target datastore is not deployed"]
    gwc["gateway-controller pair<br/>default null"]
    vic["VictoriaMetrics and VictoriaLogs on one small VM<br/>Proposed, NAMED EXCEPTION, no telemetry in Postgres"]
  end

  classDef proposed stroke-dasharray: 5 5,stroke:#888,fill:#f7f7f7
  classDef drift stroke:#c00,stroke-width:2px,fill:#fee
  classDef exc stroke:#d80,stroke-width:2px,stroke-dasharray:4 3,fill:#fff4d6
  class aca,gwc,vic proposed
  class kfk,sb,portal,rds drift
  class cot,s3turn exc
  class pgf proposed
```

Red boxes are drift against the 2026-11-12 and 2026-11-14 decisions (remove Kafka, Service Bus and Redis, one TLS edge per profile, Postgres for all data). Orange dashed boxes are named exceptions (coturn). Dashed grey boxes are Proposed or not deployed, including the VictoriaMetrics and VictoriaLogs VM, the other named exception. Sources: F32 to F35 (TEST VM), F37 to F40 (App Service, s3r.ch), F31 (TURN VM), F20 and F36 (owner Compose), F46 and F78 (host), F17, F41 to F43 (scaffold, Postgres off per F42), F83 to F86 (Kafka), F101 and F105 to F110 (coturn), [infra#1069](https://github.com/FyberLabs/infra/issues/1069) (Victoria VM).

### 2.2 State owners

One row per deployed or deployable service. `Owns` is the state only that service may write. Anything not listed is read through the owner's API or events.

| Service (repo) | Where it runs today | Datastore | Owns (state of record) |
|---|---|---|---|
| hypermesh-service (`hypermesh-plane`) | TEST VM, owner Compose | PostgreSQL, tenant RLS, `hypermesh_*` tables | devices, leases (`offered` to `refunded`), tickets, routers and WireGuard tunnels (including the gateway private key), site tokens, auditor tickets, privilege grants, payouts-due list, host release index |
| payment-service | TEST VM, owner Compose | PostgreSQL. Payout-address challenges are in Redis today when payout enrollment is on, which is drift: they move to the Payment Postgres ([payment-service#97](https://github.com/hyperme-sh/payment-service/issues/97)) | billing records, obligations, Connect enrollment, payout and refund plans, Stripe identifiers, deposit outbox |
| auth-service | TEST VM, owner Compose | PostgreSQL (membership, wallet row) plus a host-binding endpoint on the plane. SIWE challenges are in Redis when SIWE is on today (F82), which is drift: they move to the Auth Postgres ([auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59)) | tenant-session issuing, host-setup session, one payout wallet address per person |
| user-service | TEST VM, owner Compose | PostgreSQL | users, groups, organizations, bans, account closure |
| api-keys-service | TEST VM | PostgreSQL | key hash (bcrypt) and fingerprint (SHA-256), purpose, scope, revocation |
| acl-service | TEST VM | PostgreSQL | Casbin policy rows, SociACL witness, share, recovery and keyring state, contact-lane and first-contact ciphertext queues |
| marketplace-service | not located in deploy config | PostgreSQL | listings, purchases, usage records |
| ai-service | not located in deploy config | PostgreSQL | metered inference, token budgets |
| aiuditor | TEST VM | PostgreSQL (own migrations) | policy, approvals, connections, contracts, model admission |
| verification | TEST VM (compose overlay `docker-compose.verification.yaml`) | PostgreSQL, own tables (F79) | contact verification and onboarding risk results |
| events inbox (`controlplane-events`) | owner Compose | PostgreSQL, own roles | received event log and consumer deliveries |
| controlplane-edge | TEST VM | none | nothing (stateless) |
| hypermesh-gateway | TEST VM | process memory, optional history and training database roles | cached tickets, WireGuard peers, run control, caller sessions, tenant cache, rate counters |
| hypermesh-pricing | TEST VM | none | nothing (stateless clearing rounds) |
| oracles | not located in deploy config | none | nothing (no persistent state) |
| turn (allocator) | not located in deploy config | none | nothing (mints credentials only) |
| payments-access | not located in deploy config | seeded mock | nothing real (mock intent check) |
| hypermesh-contract-authority | not located in deploy config (repo not read) | per docs, durable | one-hour self-use reservations, per the docs that describe it |
| Keycloak | TEST VM | realm DB | human and service identities |
| hypermesh-host agent | each host | `$STATE_DIR` files | device identity, sell state, WireGuard private key, model cache |
| s3r.ch app and peer | Azure App Service | Gun graph, identity storage account | account link, Gun data (see [s3r.ch #279](https://github.com/FyberLabs/s3r.ch/issues/279)). The Squad pilot ledger and its Blob containers are deleted with no migration ([decision 17](../decisions/2026-11-27-v0-design-locks.md#17-squad-is-user-owned)) |
| Stripe | external | Stripe | payment, transfer, payout truth |

**Datastore target (decision 2026-11-12): PostgreSQL for every row above.** One role and one schema per service on the shared Compose Postgres (F89). Production is PostgreSQL Flexible Server with one database per service (decision 2026-11-12; private, non-HA at launch, F93, F94), and that server is not deployed (F42). The named exceptions are VictoriaMetrics and VictoriaLogs, and coturn (section 9.2). The rows below are to remove or to confirm:

| Not Postgres today | Where | Action |
|---|---|---|
| Kafka (data directory, bootstrap env var) | TEST VM: F83, F84, F85 | remove, events are the Postgres outbox |
| Service Bus | infra scaffold F16 and payment-service F87 | remove |
| Redis | SIWE challenge store F82, TEST stack F85, payout-address challenges in payment-service | **Remove (decision 2026-11-14).** SIWE challenges move to the Auth service's Postgres ([auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59)) and payout-address challenges to the Payment service's Postgres ([payment-service#97](https://github.com/hyperme-sh/payment-service/issues/97)). No production Redis; it can come back if a real need appears. Other Redis references found in the repositories on 2026-11-14 are listed in section 12, item 13 |
| Process memory | gateway run control, sessions, ticket cache F05 | state, not data of record. Keep out of the data-of-record list |
| Gun graph and identity Blob container | s3r.ch F40 | s3r.ch product storage, outside the Hypermesh service data. Confirm with s3r.ch owners |
| Stripe | external payment truth | external, stays |

Not services: `controlplane-api`, `-core`, `-db`, `-events` (library mode), `-identity`, `-keycloak`, `-models`, `-proto`, `-sdk`, `-tenancy`, `-tests`, `-billing`, `hypermesh-ticket`, `product-template`, `market-sim`. These are shared packages. They are covered in the responsibility matrix because several of them hold logic that behaves like a service.

## 3. API layers and credential families

Five layers, with the credential family each hop accepts. A request that carries two credential headers is rejected at the edge and the gateway before any lookup (F02, F04).

```mermaid
flowchart TB
  subgraph L1["Layer 1: edge and TLS (decision: one TLS owner per profile)"]
    hap["HAProxy<br/>TLS edge for TEST and every standard Compose or Helm deployment<br/>owns forwarded-header normalization"]
    cfx["Cloudflare proxy<br/>TLS edge for Fyber prod<br/>origin accepts Cloudflare only<br/>s3r.ch Workers stay; Azure compute does not migrate"]
    asv["App Service own TLS on TEST portal.test<br/>DRIFT"]
    tls2["per-service TLS in owner Compose<br/>uvicorn ssl-keyfile<br/>DRIFT"]
    cot["coturn own TLS, exposed directly<br/>NAMED EXCEPTION behind firewalls"]
  end

  subgraph L2["Layer 2: gateway and auth"]
    edge["controlplane-edge<br/>Bearer Keycloak JWT or X-Api-Key"]
    gw["hypermesh-gateway<br/>renter JWT or API key plus hm1 ticket"]
    host["host-facing routes on edge<br/>hm_dev_, hm_site_, enroll token"]
  end

  subgraph L3["Layer 3: service APIs"]
    plane["hypermesh-service /api/v1/hypermesh/*"]
    pay["payment-service /api/v1/payments/*"]
    idn["auth /auth/*, user, api-keys, acl"]
    cat["oracles /api/v1/oracles/v0/attest<br/>turn /api/v1/turn/allocate<br/>payments-access /api/v1/payments/v0/*"]
    aiu["aiuditor /api/v1/auditor/*, approvals"]
  end

  subgraph L4["Layer 4: internal RPC and events"]
    itok["X-Internal-Token calls<br/>api-keys validate, tenant owner, payment internal"]
    bus["events: per-service outbox, authenticated HTTP relay, event_inbox<br/>shared log retired, docs 510"]
    wgt["WireGuard overlay 10.77.0.0/24<br/>gateway to host :8080"]
  end

  subgraph L5["Layer 5: data"]
    pg["PostgreSQL per service, RLS by tenant"]
    mem["process memory (gateway)"]
    kvs["Key Vault secrets"]
    st["Stripe, Blob, Gun graph"]
    drf["Kafka, Service Bus<br/>DRIFT: not Postgres"]
    rds["Redis: SIWE challenges<br/>DRIFT: moves to the Auth Postgres"]
    vic["VictoriaMetrics, VictoriaLogs<br/>Proposed, NAMED EXCEPTION"]
  end

  cfx --> edge
  hap --> edge
  hap --> gw
  cfx --> sitex["Fyber prod apps<br/>s3r.ch, hyperme.sh"]
  asv -.-> portalx["portal.test"]
  edge -->|"Keycloak RS256 JWT, 900 s tenant session JWT"| plane
  edge -->|"API key becomes 300 s HS256 exchange JWT"| idn
  edge -->|"exchange JWT, X-Tenant-ID"| pay
  gw -->|"hm_gw_ bearer pull, X-Tenant-ID"| plane
  host -->|"hm_dev_ bearer"| plane
  plane -->|"X-Internal-Token and tenant-owner token"| itok
  itok --> idn
  gw -->|"API key live recheck, cached 60 s"| itok
  gw ==>|"hm1 ticket honored locally"| wgt
  plane --> bus
  pay --> bus
  plane --> pg
  pay --> pg
  idn --> pg
  gw --> mem
  pay --> st
  plane --> kvs
  bus -.-> drf
  idn -.-> rds

  classDef drift stroke:#c00,stroke-width:2px,fill:#fee
  classDef exc stroke:#d80,stroke-width:2px,stroke-dasharray:4 3,fill:#fff4d6
  classDef proposed stroke-dasharray: 5 5,stroke:#888,fill:#f7f7f7
  class asv,tls2,drf,rds drift
  class cot exc
  class vic proposed
```

Services behind the edge speak plain HTTP on an internal network (canonical HAProxy backends are loopback HTTP, F99). Internal transport between services is plain, or mTLS where a link needs it. Nothing found in the files read is mTLS today.

Credential families, one line each (all from the code and READMEs in section 10):

| Family | Shape | Who mints it | Who accepts it | Source |
|---|---|---|---|---|
| Keycloak access token | RS256 JWT, JWKS, `azp` allowlist | Keycloak | edge, gateway (local verify), services | F25 |
| Tenant session JWT | 900 s, issuer `.../tenant-session` | auth-service | edge and services | F25 |
| Host-setup session JWT | 900 s, `purpose=host_setup`, audience `hypermesh-host-setup` | auth-service | host registration routes only | F25 |
| API-key exchange JWT | 300 s HS256, issuer `.../api-key`, claim `purpose` | edge, via identity library | services and gateway (local decode) | F25, F52 |
| Org API key | `prefix.secret`, bcrypt at rest, purpose `renter`, `service` or `ir` | api-keys-service | api-keys-service validate (called by edge and gateway) | F27 |
| `hm_dev_` | host device secret, SHA-256 at rest, one-time use of the enroll token | hypermesh-service | hypermesh-service agent routes | F48 |
| `hm_gw_` | gateway service secret for ticket and tunnel pulls | hypermesh-service | hypermesh-service router routes | F50 |
| `hm_site_` | machine token bound to one `site_id` | hypermesh-service | hypermesh-service site routes, edge pass-through | F49 |
| `hm_rtr_` | named in deny-lists and in docs as the router credential | not found in the plane or gateway code | host, CLI and visor refuse it as a caller key | F47, F51 (drift, see section 9) |
| `hm1.` ticket | Ed25519 signature; legacy shared-key verification still in code until decision 16 removal lands, binds lease, device, gateway, tenant, WireGuard address, purpose, expiry | hypermesh-service | gateway, locally | F09 |
| SIWE wallet proof | EIP-4361 challenge (10-minute TTL, consumed once; in Redis today, in the Auth Postgres after [auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59)), address stored by `/auth/siwe/bind` | auth-service verifies | payout address binding only | F82 |
| SEA pubkey and SIWE (s3r.ch) | account identity and wallet login; s3r.ch sessions are asymmetric-signed JWTs with the SEA key as subject and a `purpose` claim (decision 17) | s3r.ch client and session manager | s3r.ch app | [s3r.ch #277](https://github.com/FyberLabs/s3r.ch/issues/277), [#278](https://github.com/FyberLabs/s3r.ch/issues/278) |
| Internal tokens | `X-Internal-Token`, tenant-owner token, payment-internal token, event producer tokens | per deployment | per service | F52, F53 |

### 3.1 Edge profiles and TLS terminators

Decision (2026-11-12). There are two edge profiles and exactly one TLS owner in each, plus one named exception: coturn.

| | Standard and TEST (Compose, Helm) | Fyber production |
|---|---|---|
| TLS terminator | HAProxy (`bind :443 ssl crt ...`, F97) | Cloudflare (F103) |
| Origin lock | not applicable, HAProxy is the perimeter and its NSG is open by design (F32) | origin accepts Cloudflare only: Cloudflare IPs or NSG, plus a header check. Tied to [infra #741](https://github.com/FyberLabs/infra/issues/741). s3r.ch prod has default Deny plus a header check (F37, verify the condition). hyperme.sh has none (F38) |
| Forwarded headers services trust | HAProxy normalizes them. Today it appends `X-Forwarded-For`, sets proto and port, and has no rule that removes client-supplied `X-Forwarded-For`, `X-Forwarded-Host` or `X-Real-IP` (F98). `X-Tenant-ID` is not a forwarding header: clients send it on purpose and the edge matches it to the credential's tenant (F01), so HAProxy leaves it alone | Cloudflare headers. No service-side trusted-proxy rule found |
| Service transport | plain HTTP on loopback or an internal network (F99), mTLS where needed | same behind the origin |
| Chart or bundle | Compose exists. No public Compose or Helm chart yet, and the generated manifest has no ingress (F100) | n/a |

Every other TLS terminator found in code or config is drift to remove, except the named coturn exception below:

| Terminator today | Path | Action |
|---|---|---|
| Per-service uvicorn TLS (`--ssl-keyfile`, private CA, services call `https://user:8000`) | `FyberLabs/infra:terraform/panopticon-test/owner-compose/compose.yaml` (F36, F104) | plain internal transport, or make a named link mTLS |
| App Service own TLS for `portal.test.hyperme.sh` (DNS-only record) | `FyberLabs/infra:terraform/panopticon-test/README.md` (F39) | put behind HAProxy |
| Second HAProxy generation: legacy `haproxy.cfg` beside `canonical-haproxy.cfg` | `FyberLabs/infra:terraform/panopticon-test/files/` (F80) | keep one HAProxy config, delete the other |

**Named exception: coturn (decision 2026-11-12, exception).** TURN, TURNS and the media relay are not HTTP, so neither HAProxy nor Cloudflare can front them. coturn terminates its own TLS (TURNS on TCP 443) and is exposed directly on the TEST VM and on the s3r.ch TURN VM. It is allowed only with these protections. The right-hand column shows what the files read show today:

| Required protection | Found today | Gap |
|---|---|---|
| NSG and host firewall allow only TURN, TURNS and relay port ranges | TEST NSG: 3478 UDP and 49152 to 49200 UDP from `0.0.0.0/0` (Azure rejected tags as sources), alongside 80, 443 and 51820 for other services (F32, F34). s3r.ch TURN VM has its own NSG: 3478, 443, relay range from Internet, 80 for certbot, SSH from `turn_ssh_allowed_cidrs` only, then a Deny rule (F31, F105) | No host firewall found on either VM. TEST NSG is shared with non-TURN ports. Port 80 on the s3r.ch VM is open permanently for certbot |
| No management or admin port public | TEST: "No public UDP 5349", SSH via Tailscale jump (F34, F108). s3r.ch VM: SSH only from allowed CIDRs (F105) | coturn CLI and admin settings in `coturn-start.sh` were not read |
| Rate and allocation limits | not found in the files read | GAP. Quota and bandwidth flags are not confirmed |
| Short-lived credentials from the allocate service | turn allocate mints time-limited relay credentials (F106). coturn runs in REST/HMAC mode (F109). The shared secret is read at service start through the VM managed identity, scoped to one secret (F110) | credential lifetime value and secret rotation were not read |
| Automated patching and converge | TEST VM is in the normal Ansible lane. The s3r.ch TURN host is outside the converge workflows and run by hand (F107) | no automated patching for the s3r.ch TURN host |

`https_only` on the Fyber prod App Services (`FyberLabs/infra:terraform/s3rch/main.tf`, `terraform/hyperme/main.tf`, F103) is accepted: it is the origin leg behind Cloudflare, not a second public terminator.

## 4. Data flows

### 4.1 Host enroll to active lease

Two enroll paths exist. The guided owner path (device-code sign-in, portal approval) creates a paused, uncertified device. The legacy path uses an operator-minted one-time enroll token. Both end with an `hm_dev_` device secret held by the agent.

```mermaid
sequenceDiagram
  autonumber
  actor Owner as Host owner
  participant Host as hypermesh-agent
  participant Portal as portal
  participant Edge as controlplane-edge
  participant Auth as auth-service
  participant Plane as hypermesh-service
  participant Ev as events

  Owner->>Host: run hypermesh-host installer
  Host->>Auth: device-code sign-in (Keycloak)
  Owner->>Portal: approve host in browser
  Portal->>Auth: host-setup session (900 s)
  Auth->>Plane: host binding via protected HTTP endpoint
  Plane-->>Host: paused, uncertified device plus hm_dev_ secret (shown once)
  Host->>Host: generate WireGuard key, keep private half
  Host->>Edge: POST agent/tunnel/peer (public key only), Bearer hm_dev_
  Edge->>Plane: forward
  loop every 30 s heartbeat, every 15 s job pull
    Host->>Plane: heartbeat, pull job, post result
  end
  Plane->>Host: certification job (compact_cert or path_b)
  Host->>Plane: scorecard plus image_hash
  Plane->>Ev: hypermesh.cert.path_b.passed.v1
  Plane-->>Host: sell resume allowed after certification
```

Sources: F46, F48, F78, F11, F25. The signed host build, owner approval and heartbeat proof for the Mac path are still open work per the plane README, so that path is not drawn as complete.

### 4.2 Renter payment, lease start, chat session

```mermaid
sequenceDiagram
  autonumber
  actor Renter
  participant Edge as controlplane-edge
  participant Plane as hypermesh-service
  participant Pay as payment-service
  participant Stripe
  participant Bus as owner outbox and HTTP relay
  participant Host as hypermesh-agent
  participant Gw as hypermesh-gateway

  Renter->>Edge: POST leases (JWT or API key)
  Edge->>Plane: create lease, state offered
  Plane->>Pay: POST payments/usdc/lease-payments (route name is drift, v0 is USD)
  Pay->>Stripe: create USD checkout on the platform account
  Stripe-->>Edge: webhook (public path)
  Edge->>Pay: forward webhook
  Pay->>Pay: one Postgres transaction: payment state plus outbox row payment.succeeded (F149)
  Pay-->>Bus: relay delivers payment.succeeded (derivative fact, registry says v3)
  Bus-->>Plane: HTTP inbox delivery
  Note over Plane: HIGH H9: lease paid then starting follows the event, not a committed read (F11)
  Plane->>Plane: lease paid then starting, allocate WireGuard peer
  Plane->>Host: job lease_start
  Host->>Host: start container, wait for health, report image_hash
  Host->>Plane: tunnel ack plus lease_start passed
  Plane->>Plane: lease active, sign hm1 ticket
  Plane-->>Bus: hypermesh.lease.started.v1 (derivative fact)
  loop every 30 s
    Gw->>Plane: GET gateway/tickets and tunnels, Bearer hm_gw_
  end
  Gw->>Gw: apply WireGuard peer on wg-hm
  Renter->>Gw: POST v1/chat/completions (JWT or key)
  Gw->>Gw: check ticket locally, rate limit, safety screen
  Gw->>Host: proxy to overlay address :8080 over WireGuard
  Host-->>Gw: stream completion
  Gw-->>Renter: stream completion
  Gw->>Plane: queued usage counters (metrics endpoint)
```

**Rule (decision 2026-11-12): payment state and lease-contract confirmation are committed in ACID Postgres transactions.** The payment service commits the payment and its outbox row together (F149). That part fits the rule. The plane README says the lease moves `paid` to `starting` on the payment event (F11), so lease confirmation depends on event delivery today. That is rated High (H9). Decision (2026-11-12): money state commits only in the owning service's ACID transaction. Events go to that service's outbox, then an authenticated HTTP relay, then the consumer's event_inbox, deduped by event id. The shared `controlplane_events` log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). The plane still decides paid and start from the payment event payload ([plane #100](https://github.com/hyperme-sh/hypermesh-plane/issues/100)). The plane handler code was not read, so the High rating rests on the README (section 11).

Sources: F04, F06, F09, F11, F14, F18, F22, F70, F149. The webhook hop through the edge follows the edge README's public-path list (F02). Whether Stripe webhook handling in payment-service is idempotent was not verified in code (section 11).

### 4.3 Settlement and payout

```mermaid
sequenceDiagram
  autonumber
  participant Plane as hypermesh-service
  participant Host as hypermesh-agent
  participant Pay as payment-service
  participant Stripe
  participant Ev as events inbox

  Note over Plane: window ends or host stops or host goes offline (sweep 30 s)
  Plane->>Plane: lease suspended, close_requested_at set
  Plane->>Host: lease_stop job
  Host-->>Plane: stop result
  Plane->>Pay: settle delivered minutes (billing-records undelivered or complete)
  Pay-->>Plane: refund of unused time, delivered gross fixed
  Plane->>Plane: conditional finish: lease ended, revoke ticket, detach tunnel
  Plane-->>Ev: hypermesh.lease.outcome.v1 (owner outbox, relay over HTTP)
  Ev-->>Pay: POST payments/internal/lease-outcomes, Idempotency-Key is the event id (F148)
  Plane-->>Ev: hypermesh.payout.due.v1 (named in README, not in registry)
  Note over Pay: HIGH H8: obligation and allocation are derived from the delivered event (F147)
  Pay->>Pay: one Postgres transaction: inbox, allocation, obligation, outbox row payment.obligation.recorded.v1
  Pay->>Stripe: Connect transfer to host account (default off)
  Pay->>Stripe: weekly bank payout at or above 5 dollars
```

Sources: F11, F12, F19, F20, F21, F71, F147, F148 and the payment figures in `prod-infra-buildout-roadmap-2026-11-05.md`. Live transfers are default-off and need counsel approval (F13 notes the policy).

**Payment rail in v0 (decision 2026-11-12): USD checkout through Stripe, plus Connect USD payouts.** A renter pays for a lease in USD through Stripe Checkout, and the charge settles to the platform Stripe balance in USD. Hosts are paid in USD through Stripe Connect to a bank account. The stablecoin renter payment method has been out of v0 for about two months, and so has the onramp top-up. No other payment rail is drawn. [docs #511](https://github.com/hyperme-sh/hypermesh-docs/pull/511) marks USDC and stablecoin as post-v0 across the docs. Stablecoin checkout and the USDC config are off by default in code. These still describe stablecoin and are drift under the decision (D30, M15): `public-bundle/payments.md` says renters pay in USDC on Base through Stripe (F74), the payments design is `design/payments-usdc-onramp.md` (F13), and payment-service still carries `onramp.py` (sandbox top-ups, off unless an env flag is set) and a `usdc_config.py` guard whose message says to use Stripe stablecoin payments (F150, F151). The `payments/usdc/lease-payments` route name (F22) and `net_usdc_atoms` (F152) are a v0 go-live blocker on [payment-service #73](https://github.com/hyperme-sh/payment-service/issues/73), which makes `net_usdc_atoms` and `host_wallet` nullable for USD and Connect obligations. Companions: [plane #102](https://github.com/hyperme-sh/hypermesh-plane/issues/102) moves to `/payments/usd/lease-payments` with USD as the default currency, [billing #31](https://github.com/hyperme-sh/controlplane-billing/issues/31) adds the checkout URL and status, and [portal #113](https://github.com/hyperme-sh/controlplane-portal/issues/113) adds the Pay button and return URL. An optional USDC host payout is not part of v0.

**Money state is committed in ACID Postgres transactions. Decision (2026-11-12):** money state commits only in the owning service's ACID transaction. Settlement is committed in the payment service's own transaction, behind a row lock on the billing record (F147). The payment service writes its derivative events (`payment.succeeded`, `payment.obligation.recorded.v1`) into its owner outbox in the same transaction. Events go per-service outbox, then an authenticated HTTP relay, then the consumer's event_inbox, deduped by event id. The shared `controlplane_events` log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). The obligation is computed from payment-owned committed state. The plane outcome is checked against that state and does not create it. Today the payout obligation is still created only when the plane's lease-outcome event is delivered over HTTP. It is a single idempotent transaction and it rejects an outcome that does not match the payment-owned settled amount, but it is still money state derived from an event, so it is rated High (H8, [payment-service #71](https://github.com/hyperme-sh/payment-service/issues/71)).

**Failure refund rule (F73, from the payments design).** It applies when a host fails a health or instance check during a lease. Every refund is a Stripe refund of the lease payment. The source says it goes back to the paying wallet as stablecoin, which is drift under the USD-only v0 decision (D30). In v0 it returns to the original USD payment method.

| Lease | Used before the failure | Renter gets | Host is owed |
|---|---|---|---|
| Time-based, 15 minutes or longer | more than 30% | the unused share back | the delivered time |
| Time-based, 15 minutes or longer | 30% or less | a full refund | nothing |
| Time-based, shorter than 15 minutes | any | a full refund | nothing |
| Per-1,000-token charge | n/a | this schedule does not apply to a failed token meter | n/a |

The "refund of unused time" arrow in the diagram is the partial case. The thresholds are documented. The payment-service code that applies them was not read (section 11.2).

**Decided 2026-11-27: the SIWE payout-wallet binding is cut** ([decision 3](../decisions/2026-11-27-v0-design-locks.md#3-no-siwe-payout-wallet-binding)). SIWE login stays required for s3r.ch, and its challenge store is the Auth Postgres. Payouts are USD through Connect only, so no wallet is bound for payouts.

### 4.4 s3r.ch catalog calls (spine C)

```mermaid
sequenceDiagram
  autonumber
  actor U as s3r.ch user
  participant App as s3r.ch app (server side)
  participant Edge as controlplane-edge
  participant Keys as api-keys-service
  participant Turn as turn allocator
  participant Orc as oracles
  participant Pa as payments-access

  U->>App: action needing TURN or attest
  App->>Edge: Bearer API key (purpose service), X-Tenant-ID
  Edge->>Keys: POST internal/validate with X-Internal-Token
  Keys-->>Edge: key valid, tenant, purpose
  Edge->>Edge: exchange to 300 s HS256 JWT, strip raw key
  alt TURN
    Edge->>Turn: POST turn/allocate
    Turn-->>App: time-limited relay credentials
  else attest
    Edge->>Orc: POST oracles/v0/attest (marketplace tenant)
    Orc-->>App: observation, default upstream is mock
  else paid access check
    Edge->>Pa: POST payments/v0/intent (mock quote)
  end
  App-->>U: result
  Note over App,Edge: browser never holds these keys. See s3r.ch issue 277 and 278
```

Sources: F27, F28, F29, F30, F52. The brief's claim that s3r.ch runs its APIs in its own spanopticon tenant does not match the oracles and payments-access READMEs, which say they use the marketplace tenant. `API_KEYS_ORACLES_TENANT_ID` is the only code-level s3r.ch tenant hook found (F28). This is flagged in section 9 (D12).

## 5. Events and messaging map

**Target. Decision (2026-11-12): PostgreSQL is the only event transport (Option B).** A producer writes the event row into its own outbox, in its own schema or database, in the same database transaction as its state change. An authenticated HTTP relay delivers it to the consumer's event_inbox, which dedupes by event id. The relay claims outbox rows without waiting on a row another worker already holds, and it acknowledges after the handler commits. One registry file (`src/controlplane_events/schemas/registry.json` in `controlplane-events`) is the only list of event names, versions, owners and consumer groups. Kafka and Azure Service Bus are not part of the target. Where they still exist they are drift to remove (section 5.2). The shared `controlplane_events` log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)).

**Events are derivative facts (decision 2026-11-12).** Payment state and lease-contract confirmation are committed in ACID Postgres transactions in the owning service. An event reports a commit that already happened, and it is emitted from that commit through the outbox. No financial state may depend on an event log or on lower-guarantee messaging. Two paths break this today: payout obligations from the plane outcome event (H8) and lease confirmation from `payment.succeeded` (H9). The payment deposit already follows the rule (F149).

**Decision (2026-11-12): Option B.** The production path is a per-service outbox in the owning schema, an authenticated HTTP relay, and the consumer's event_inbox, deduped by event id (F19, F20, F89). The shared log table `controlplane_events` (F14, F18) is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). Code and READMEs that still treat it as the production path are drift to remove (D28). Section 5.4 keeps the reasoning.

```mermaid
flowchart LR
  subgraph PROD["Producers"]
    pl["hypermesh-service<br/>lease, device, cert, payout"]
    py["payment-service<br/>payment, obligation, billing, budget"]
    us["user-service<br/>user, group"]
    ac["acl-service<br/>acl, sociacl"]
    ai["aiuditor<br/>admission, approval, contract"]
    mk["marketplace-service<br/>listing, purchase"]
    ais["ai-service<br/>tokens.used, budget.depleted"]
    au["auth-service<br/>login, token issued"]
    eg["controlplane-edge<br/>gateway_api_access_v1, optional"]
    tu["turn<br/>turn.allocate.v1"]
  end

  subgraph PG["PostgreSQL: the only event transport (target)"]
    subgraph B["Option B, production path: outbox in the owning schema or database"]
      ob["service_outbox<br/>written in the state-change transaction"]
      rl["authenticated HTTP relay<br/>up to 8 destinations"]
      inb["consumer event_inbox<br/>deduped by event id"]
    end
    subgraph A["Retired pattern, not a lab default"]
      log["controlplane_events shared log<br/>retired, docs 510"]
    end
  end

  subgraph CONS["Consumers (groups named in registry or README)"]
    cpl["hypermesh-service-controlplane-events<br/>reads payment.succeeded"]
    cpy["payment groups: README says payment-service-controlplane-events,<br/>registry says payment-service-lease-outcomes"]
    cai["ai-service, marketplace, acl, aiuditor<br/>event consumers (groups not found)"]
  end

  subgraph DRIFT["Drift to remove (not part of the target)"]
    kf["Kafka kafka:19092<br/>TEST compose and refresh script"]
    sb["Azure Service Bus topic controlplane.events.v1<br/>infra scaffold and optional publisher code"]
    sl["README and code that still name the shared log<br/>retire the pattern, docs 510"]
  end

  pl --> ob
  py --> ob
  us --> ob
  ac --> ob
  ai --> ob
  mk --> ob
  ais --> ob
  au --> ob
  tu --> ob
  ob --> rl
  rl --> inb
  rl -->|"lease-outcomes HTTP, HIGH H8"| py
  inb --> cpl
  inb --> cpy
  inb --> cai
  eg -->|"best effort POST /events"| inb
  pl -.->|"retired pattern"| log
  log -.-> cpl
  log -.-> sl
  pl -.->|"TEST today"| kf
  py -.->|"optional publisher"| sb

  classDef drift stroke:#c00,stroke-width:2px,fill:#fee
  class kf,sb,sl,log drift
```

Sources: F14, F15, F18 to F20, F62, F67, F83 to F89, F147, F148. The registry lists only two consumer groups. Groups for other consumers were not found.

### 5.1 Delivery, retry and idempotency (Postgres paths and the rest)

| Path | Producer write | Delivery | Retry | Idempotency | Dead letter | Source |
|---|---|---|---|---|---|---|
| Retired pattern, still in code: shared log | `publish_in_session` on the caller's transaction (rollback drops the event) | consumer claims a delivery row, wakes on `NOTIFY` | row stays claimable on failure | claims are idempotent per the events suite | dead deliveries counted by `delivery_counts_sync`. `strict_delivery` routes invalid events to the retry and dead path | F18 |
| Production path (Option B): outbox plus HTTP relay | `outbox.enqueue` on the caller's transaction, outbox in the owning schema | relay claims a free outbox row and skips a row another worker holds, acknowledges only after the HTTP send succeeds | a failed send rolls back the acknowledgement and retries | receivers must dedupe by event UUID. The inbox forward callback commits together with its delivery row | not stated | F19, F20, F89 |
| Payment deposit outbox | `payment.succeeded.v3` written into the owner-local `service_outbox` in the deposit transaction. It follows the rule that money state commits first and the event is derivative (F149) | owner relay, `build_deposit_relay` returns a relay only for a Service Bus publisher | n/a once Service Bus is removed | not stated | not stated | F87 |
| Plane lease outcome to payment-service | plane owner outbox, relayed over HTTP | `POST /payments/internal/lease-outcomes`, plane producer bearer token, `Idempotency-Key` must equal the event id | relay retries until HTTP success. The inbox commits before it answers | inbox row per event id with a payload digest. A replay with a different digest is a 409 | not stated | F148 |
| Edge access events | optional, `CPEDGE_API_ACCESS_EVENTS` | best effort, bounded | bounded | idempotency key plus event identity sent | none | F67 |
| Plane to pricing | timer, `POST /v1/rounds/realtime` every 900 s | direct HTTP | 3 attempts inside a 2 s client budget | stateless service | none | F56 |
| Gateway usage counters | in-process queue | post to plane metrics | not stated | not stated | none | F70 |
| Host jobs | control plane enqueues, agent pulls every 15 s | pull | agent re-pulls | result post per job id, `lease_start` refuses a second running lease | none | F46 |

Registry and README mismatches that must converge on one contract (these stay open as part of H5):

- `payment.succeeded` is v1 in the events and plane READMEs, v3 existing and v4 reserved in the registry (D2).
- `hypermesh.payout.due.v1` is named in the events README and is absent from the registry (D9).
- The payment consumer group is `payment-service-controlplane-events` in the README and `payment-service-lease-outcomes` in the registry (D9).
- The registry owner of `hypermesh.lease.outcome.v1` is `hypermesh-plane` while other plane events use `hypermesh` (D13).

### 5.2 Kafka and Service Bus still present: drift to remove

| Item | Where | Source | Action |
|---|---|---|---|
| Kafka bootstrap env var written by TEST refresh | `FyberLabs/infra:terraform/panopticon-test/files/refresh-test.sh` | F83 | delete the line and the Kafka container, point consumers at the Postgres outbox |
| Kafka data directory | `terraform/panopticon-test/startup.sh.tpl` | F84 | delete |
| Kafka and Redis named in the VM sizing text | `terraform/panopticon-test/variables.tf` | F85 | update the sizing text once Kafka and Redis are removed (Redis by decision 2026-11-14), re-measure the 21-container working set without them |
| Kafka in the rollback deny list | `terraform/panopticon-test/files/plane-reconcile.py` | F86 | delete the name from the list |
| TEST README: "The deployed test plane uses Kafka" | `terraform/panopticon/README.md` | F16b | rewrite |
| Service Bus topic, subscription (max delivery 10) and connection-string secret | `terraform/panopticon/servicebus.tf`, `README.md` | F16, F90 | delete the resources and the Key Vault secret name |
| Optional Service Bus publisher path | `hyperme-sh/payment-service:src/payment_service/deposit_outbox.py` | F87 | remove the publisher branch and the `build_deposit_relay` condition |
| acl-service optional `azure-servicebus` package path | `hypermesh-docs/public-bundle/deployment-scenarios.md` | F92 | remove from the README and docs |

Further references found in a second pass (all drift to remove, Postgres only):

| Repository | Where | Source | Action |
|---|---|---|---|
| infra | `README.md`, `docs/PLATFORM.md`, `docs/PRODUCTION-ROADMAP-INVENTORY.md`, `docs/SERVICE-PORTS.md`, `docs/azure-hypermesh-public-network.md` | F111 to F115 | rewrite to Postgres outbox, drop the Service Bus and Kafka lines and the `5671` rule |
| infra | `config/environments/production.yaml`, `config/azure-inventory.yaml` | F116, F117 | drop the Service Bus secret name and namespace entries |
| infra | `scripts/verify-infrastructure.py` checks for the Kafka bootstrap value and the Service Bus Terraform file, so it fails once either is removed | F118 | change the expectations in the same PR that removes them |
| infra | legacy `docker-compose.vm.yaml` under `owner-compose/operator-smoke/legacy-deployment/` | F119 | remove the Service Bus settings |
| plane | `azure-servicebus` dependency, `scripts/check-release-transport.py`, the Service Bus payment consumer builder (seen in a historical test copy under infra, plane source location not read) | F120 to F122 | remove ([plane #95](https://github.com/hyperme-sh/hypermesh-plane/issues/95)) |
| payment-service | `access_events.py`, `accounting_api.py`, and the deposit outbox | F87, F123, F124 | remove ([payment-service #68](https://github.com/hyperme-sh/payment-service/issues/68)) |
| docs | `scale-wiring.md`, `panopticon-control-plane.md`, `analytics.md`, `product-design.md`, `jobs-and-loaders.md`, `router-door.md`, `public-bundle/control-plane.md` | F125 to F131 | align ([docs #507](https://github.com/hyperme-sh/hypermesh-docs/issues/507)) |

Removal tracker: [infra #934](https://github.com/FyberLabs/infra/issues/934) for infra, the two issues above for plane and payment-service, docs #507 for docs.

Note: the sources already point this way. The cleanup roadmap says no Kafka service in the Compose file and that events are the Postgres outbox (F88), the infra README calls Service Bus a future option (F90), and the deployment doc says the self-hosted default is PostgreSQL (F91). The 2026-11-12 decision also removes the Service Bus "future option".

### 5.3 Scale later

Postgres-first is the current decision. Plan for scale later, and do not build any of the following yet. Keep these four seams clean so each one can be added without rewriting services:

1. **Outbox consumer interface.** Every consumer goes through the claim, handle, acknowledge calls in `controlplane-events` (`relay_batch`, delivery claims, F18, F19). No service reads another service's outbox table with SQL (F89). Replacing the claim implementation later stays a library change.
2. **Partitioning.** Keep the tenant id and an event time column on every outbox and event row and keep them in the index path, so range or hash partitioning by tenant or by day can be added. Pruning already exists as a daily loop in payment-service (F21).
3. **Read replicas.** Keep read-only paths (catalog browse, usage views, reconciliation reports) on separate routes and a read-only role, so they can be pointed at a replica later. Lease state and payment state stay on the primary. The launch server is private and non-HA (F94).
4. **Connection pooling.** Each service has explicit pool limits and the sum fits the server connection budget (F95). Add a pooler only when that sum nears the budget. `controlplane-tenancy` sets the PostgreSQL tenant variable with `set_config('app.current_tenant_id', ..., true)` (F55). The `true` makes it transaction-local, so it is safe behind a transaction-mode pooler.

One logical database per service (F93) is also the unit that can move to its own server later. Signals to watch are already in the monitoring list: database saturation and connections, and oldest pending event (F102). Recovery targets are RPO 4 hours and RTO 2 hours (F96).

### 5.4 Delivery shape: Decision (2026-11-12): Option B

Both shapes already exist in code (section 5). Decision (2026-11-12): Option B, a per-service owner outbox, an authenticated HTTP relay and the consumer's event_inbox, for production and for the standard Compose and Helm bundle. The shared `controlplane_events` log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). The comparison and reasoning below are kept as the record of why.

| | Option A: shared `controlplane_events` log | Option B: per-service outbox plus HTTP relay |
|---|---|---|
| Producer write | `publish_in_session` into one shared table (F18) | `outbox.enqueue` into the owning service's schema (F19, F89) |
| Delivery | consumer claims delivery rows and wakes on `NOTIFY` | relay claims a free outbox row and posts to each destination's event_inbox (F20) |
| Fits one database per service | No. Every producer and consumer needs access to one shared table, so one database | Yes. Each service reads and writes only its own schema (F89, F93) |
| Moving parts | one library, one table | an outbox per service, a relay process and an inbox per consumer, and a secret per link (F53) |
| Failure surface | a hot shared table is one lock and one backlog for every service | relay lag and a per-link token to rotate. Receivers dedupe by event UUID |
| Scale seams (section 5.3) | partitioning and pruning apply to one large table | partitioning and pruning apply per service |
| Today | plane README names it the default (F14) | roadmap and owner Compose use it (F15, F20, F89). The payment deposit outbox is already owner-local (F87) |

**Decision (2026-11-12): Option B for Fyber production and for the standard Compose and Helm bundle.** It matches the production target of one logical database per service (F93) and the cleanup roadmap's rule that outbox tables live in the owning schema (F89). It keeps every service's tables private, which a shared log cannot do once databases are split. Option A, the shared `controlplane_events` log, is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). The registry ([controlplane-events #44](https://github.com/hyperme-sh/controlplane-events/issues/44)) names Option B as the production path. Any code or README that still treats the shared log as the production path is drift to remove (D28), starting with the plane README default (F14). Option B also supports the money rule: each service commits its own state and its own outbox row in one transaction, so the event never decides the state.

## 6. Deploy and infrastructure topology

Two edge profiles. Profile A (TEST and every standard Compose or Helm deployment) keeps HAProxy as the TLS edge. Profile B (Fyber production) is locked by [2026-12-10 production architecture](../decisions/2026-12-10-production-architecture.md): Cloudflare is the public edge; owner HTTP services sit on internal ACA Consumption (`cae-pano-prod-owners`); HAProxy, coturn, and gateway share the Edge scaling unit behind a Standard Azure Load Balancer. Azure compute does not migrate to Workers. s3r.ch runs four Cloudflare Workers (pages and peer, prod and test) and they stay. Worker canary, rollback and prod static publishing by channel tag are a deploy-policy gap (M16, [infra #949](https://github.com/FyberLabs/infra/issues/949)), not drift. PostgreSQL is the only datastore and event transport in both. Red boxes are drift to remove. Orange dashed boxes are named exceptions. Dashed grey boxes are Proposed or not yet deployed in code.

```mermaid
flowchart TB
  users["Renters, hosts, s3r.ch users"]

  subgraph PA["Profile A: TEST and standard Compose or Helm (HAProxy is the TLS edge)"]
    dnsonly["DNS-only records<br/>api, chat, auth, turn .test.hyperme.sh and wg"]
    hapx["HAProxy<br/>TLS termination, ACME, forwarded-header normalization<br/>backends are plain HTTP on loopback"]
    subgraph RGT["rg-pano-test: vnet 10.13.0.0/16"]
      nsg["NSG nsg-pano-test<br/>in: 80, 443 TCP, 51820 UDP, 3478 UDP, 49152-49200 UDP from 0.0.0.0/0<br/>SSH via Tailscale jump<br/>8010 and 8011 not public"]
      vm["vm-pano-test Ubuntu 24.04<br/>Standard_B4as_v2 16 GiB<br/>Compose stack, single PostgreSQL instance<br/>coturn container: NAMED EXCEPTION, own TLS"]
      dd["data disk (create_option Empty)<br/>no VM backup vault"]
      kfd["Kafka container<br/>DRIFT: remove"]
      nsg --> vm
      vm --- dd
      vm -.-> kfd
    end
    portalx["portal.test App Service B1, DNS-only<br/>DRIFT: own TLS, outside HAProxy"]
    stdc["Standard Compose or Helm bundle<br/>HAProxy in front of plain-HTTP services<br/>no public chart yet, planned for v1"]
  end

  subgraph PB["Profile B: Fyber production (locked 2026-12-10)"]
    cfp["Cloudflare public edge: HTTPS 443<br/>sites, auth, portal, gateway.hyperme.sh<br/>Workers for s3r.ch pages and peer"]
    wk["s3r.ch Workers, four scripts<br/>GAP: canary, rollback, channel tags (infra 949)"]
    edgeu["Edge scaling unit<br/>B2s_v2 plus 0 to N D4s VMSS, Standard LB<br/>coturn plus gateway plus HAProxy<br/>UDP 51820 WG, TURN ports, 443 tunnel fallback<br/>wgctrl peer sync, probes plus rollout alert mask"]
    edgehap["Edge HAProxy HTTP frontends<br/>auth, portal, gateway on 443"]
    lock["Origin lock HTTP only: CF IPs or NSG plus header check<br/>tie to infra 741"]
    sw["s3r.ch web app B1<br/>ip_restriction default Deny plus header check"]
    sp["peer app and prod peer edge"]
    hw["Marketing sites on App Service<br/>fyberlabs, hyperme.sh, s3r.ch, windage, brewnix"]
    subgraph RGP["cae-pano-prod-owners: VNet internal ACA Consumption"]
      owners["Owner HTTP services on internal ACA env<br/>VNet external app ingress, tag image vX.Y.Z"]
      ppg["PostgreSQL Flexible Server plus Victoria<br/>private in VNet"]
    end
    psb["Service Bus Standard<br/>DRIFT: remove"]
  end

  subgraph FND["foundation (shared)"]
    kvs["Key Vault kv-fyber-cg47 (shared)"]
    acr["ACR"]
    tfs["tfstate storage account"]
    mon["Log Analytics, App Insights"]
  end

  subgraph CI["GitHub Actions on self-hosted debrunner runners"]
    tfa["Terraform Apply"]
    ans["Ansible apply and converge"]
    rec["Reconcile production releases<br/>every 15 min"]
    lane["one shared concurrency group: deploy, queue max"]
    own["owner repo main builds ghcr runtime:test"]
  end

  users --> dnsonly
  dnsonly --> hapx
  hapx --> vm
  users --> cfp
  cfp --> wk
  cfp --> lock
  lock --> edgehap
  lock --> sw
  lock --> sp
  lock --> hw
  edgehap --> edgeu
  edgehap --> owners
  users -.->|"UDP 51820, STUN/TURN direct"| edgeu
  dnsonly -.-> portalx
  tfa --> lane
  ans --> lane
  rec --> lane
  lane --> FND
  own -->|"image push by tag, digest verifies"| acr
  vm -->|"managed identity reads"| kvs
  sw -->|"Key Vault references"| kvs
  vm -->|"git clone deploy/test"| gone["FyberLabs/panopticon (archived)"]

  classDef proposed stroke-dasharray: 5 5,stroke:#888,fill:#f7f7f7
  classDef drift stroke:#c00,stroke-width:2px,fill:#fee
  classDef exc stroke:#d80,stroke-width:2px,stroke-dasharray:4 3,fill:#fff4d6
  class stdc proposed
  class kfd,portalx,psb,gone drift
  class edgeu exc
```

Sources: F17, F31 to F45, F64, F75, F76, F83, F93, F94, F97 to F101, F103, and [2026-12-10 production architecture](../decisions/2026-12-10-production-architecture.md). Production **topology** is locked; rollout, DNS cutover, and release authority remain gated as in the production roadmap (F17). The diagram mixes code-grounded TEST (Profile A) with the locked production target (Profile B). Production CI paths are drawn from workflow files that exist.

What each profile requires:

| | Profile A (TEST, standard) | Profile B (Fyber prod) |
|---|---|---|
| TLS edge | HAProxy | Cloudflare public; Edge HAProxy terminates origin TLS for auth, portal, gateway |
| Origin lock | none, HAProxy is the perimeter | Cloudflare only for **HTTP/HTTPS** origins: IPs or NSG plus header check (infra #741). WireGuard, STUN/TURN, TURNS SNI passthrough, and relay UDP use direct Edge/LB rules, not the HTTP lock |
| Owner APIs | Compose on TEST VM | VNet-internal ACA (`cae-pano-prod-owners`); VNet-reachable app ingress, not public internet |
| Data plane | gateway container on TEST VM | gateway (+ HAProxy, coturn) on Edge VMSS; UDP 51820 via Standard LB; WG on 443 fallback |
| Forwarded headers | HAProxy replaces client-supplied `X-Forwarded-For`, `X-Forwarded-Host` and `X-Real-IP` before services see them (not done today, F98). `X-Tenant-ID` is kept | Cloudflare sets them, origin trusts only Cloudflare ranges |
| Datastore | **Decision: PostgreSQL for all service data.** Per service: one role and one schema on the shared Compose Postgres F89. Prod (decision 2026-11-12): Flexible Server with one database per service F93, which is off F42. **Redis is not an exception (decision 2026-11-14):** SIWE challenges go to the Auth Postgres and payout-address challenges to the Payment Postgres ([auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59), [payment-service#97](https://github.com/hyperme-sh/payment-service/issues/97)). The named non-Postgres stores are VictoriaMetrics and VictoriaLogs (one small VM, no telemetry in Postgres) and, for TLS, coturn. **Not Postgres today and still to settle:** Kafka data directory F84 (remove). s3r.ch Gun graph and identity Blob F40 (confirm scope). Process memory in the gateway F05. | GAP. Target server not deployed in prod. TEST is a single instance. Redis removal is tracked in [auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59) and [payment-service#97](https://github.com/hyperme-sh/payment-service/issues/97). |
| Events | Postgres outbox | Postgres outbox |
| Backup | TEST: dump and restore-check timers only (F81), no VM vault, data disk rebuilt blank (F35) | RPO 4 hours and RTO 2 hours are targets (F96). Restore not yet rehearsed because the server is off |

Profile B origin-lock coverage. The Cloudflare-only lock applies to **HTTP/HTTPS** routes only (not WireGuard, STUN/TURN, or TURNS SNI passthrough on the Edge unit):

| Fyber prod origin | Platform | Lock today | Target |
|---|---|---|---|
| s3r.ch web app | App Service B1 | `ip_restriction` default Deny plus a header check (F37, verify the condition) | verify, then keep |
| s3r.ch peer app and prod peer edge | App Service | not read | same rule as the web app |
| hyperme.sh web app | App Service, shared S1 plan | none (F38) | restrict to Cloudflare after its DNS record is proxied ([infra #939](https://github.com/FyberLabs/infra/issues/939)) |
| Owner HTTP services (plane, payment, auth, …) | ACA `cae-pano-prod-owners` (locked target) | implementation in progress | Internal environment; **external app ingress on that environment** so Edge and portal on the VNet can call owners. No internet-published ACA URL |
| `auth.hyperme.sh`, `portal.hyperme.sh`, `gateway.hyperme.sh` | Edge HAProxy HTTP frontends on the scaling unit | locked | Cloudflare → Edge HAProxy → internal backends or gateway containers. `gateway.hyperme.sh` DNS in Terraform |
| Edge WireGuard, STUN/TURN, relay UDP | Standard LB and instance public IPs on the scaling unit | not the HTTP origin lock | Direct NSG and LB rules; traffic does not pass through Cloudflare's HTTP proxy |

Locked 2026-12-10 ([production architecture](../decisions/2026-12-10-production-architecture.md)): public HTTPS is limited to the marketing sites, `auth.hyperme.sh`, `portal.hyperme.sh`, and `gateway.hyperme.sh` (renter API and HTTPS-proxied WireGuard fallback). Decision 14 of 2026-11-27 is superseded for placement; Cloudflare remains the public edge.

CI deploy paths by workflow. Names are from the `FyberLabs/infra/.github/workflows` listing. Only rows marked "read" had their contents read.

| Path | Purpose | Writes to | Notes |
|---|---|---|---|
| `terraform-apply.yml` | applies Terraform layers (`panopticon-test` after `monitoring` and `entra`) | Azure | named in the panopticon-test README |
| `ansible-apply.yml` | converges VMs | TEST VM and others | name only |
| `release-reconcile.yml` (read) | production release reconcile. It runs every 15 minutes (cron `7,22,37,52 * * * *`), on dispatch, and after a successful Terraform Apply (F64). The daily stable-tag job described in the staged promotion design is not built yet ([infra #886](https://github.com/FyberLabs/infra/issues/886) is open, F65) | production app releases, App Service slot, Container Apps revision weights | joins the shared `deploy` lane. Uses the `production` environment |
| `container-updates.yml` (read) | weekly pin proposals, currently the GitLab version | opens a PR | declares `concurrency: group: deploy`, `queue: max`, `runs-on: [self-hosted, linux, x64, debrunner]` |
| `deploy-lane-ci.yml` | checks the shared deploy lane | none | name only |
| `nightly-integration.yml` (read, first lines) | the nightly integration batch: one daily run at 06:23 UTC (01:23 New York), a planned matrix of suites run one at a time, one concurrency group that cancels a superseded run, `environment: test` (F134) | TEST (CI only) | the only place full integration runs (section 13.6) |
| `nightly-framework-tests.yml` (read) | unit and lint checks of the nightly harness itself on pull requests and pushes (F135) | none | no integration run |
| `startup-identity-contracts.yml` (read) | unit tests for `scripts/startup-identity` (F133) | none | belongs to the startup fixture work (section 13.2) |
| `deploy-test-owner-portal.yml`, `deploy-test-self-use.yml` | TEST portal and self-use stack | TEST | name only |
| `gateway-failover.yml` | gateway active and standby swap | gateway-controller pair (default null, so unused today) | name only |
| `service-health.yml`, `terraform-drift.yml`, `turn-media-probe.yml`, `runner-network-check.yml` | probes and drift | none | names only |
| `s3rch-prod-static.yml`, `s3rch-test-static.yml`, `s3rch-peer-contracts.yml` | s3r.ch static build and peer contract checks | s3r.ch apps | names only |
| owner repos (`package.yml`) | build image on push to `main` | `ghcr.io/hyperme-sh/<repo>/runtime:test` | per service READMEs |

**Release selection: the sources disagree (D23).** The production roadmap, gap 3, says an approved production release selects an already-qualified image by immutable digest and that a tag is only a selector (F77). The owner rules in the docs repository say not to pin running services to versions, commit SHAs or image digests, and to use digests only to record or verify which binary was built (F132). The staged promotion design (F68) and the infra daily-tag issue (F65) say production follows a channel tag or a minor line, and that the release manifest names the digest for verification only. Today the s3r.ch reconciler and the repo-access production path still select by digest (F65). The drawing follows the channel-tag rule. Gap 3 needs rewording so a digest at most verifies what a tag resolved to.

## 7. Responsibility matrix

Rows marked DECIDED were settled by the 2026-11-12 decisions. `Owners` lists every component found doing the job, with the finding that shows it. A row with two or more independent owners is flagged `DUPLICATED`. Rows with one owner are listed so gaps are visible. `GAP` means nobody was found.

| Responsibility | Owners found | Count | Verdict |
|---|---|---|---|
| TLS termination | **Decision: one owner per profile.** HAProxy for TEST and every standard Compose or Helm deployment (F97). Cloudflare for Fyber prod only (F103). **Named exception: coturn** terminates its own TLS and is exposed directly, behind NSG and host firewall, rate limits and short-lived credentials (F101, F31, F105 to F110). **Drift to remove, each with its path:** per-service uvicorn TLS in `FyberLabs/infra:terraform/panopticon-test/owner-compose/compose.yaml` (F36, F104). App Service own TLS for portal.test, `panopticon-test/README.md` (F39). Second HAProxy generation, legacy `haproxy.cfg` beside `canonical-haproxy.cfg` (F80). | 1 per profile, 1 exception, 3 drift | DECIDED. Remove the three drift terminators and harden the coturn exception (section 3.1). `https_only` on Fyber prod App Services is the accepted origin leg behind Cloudflare. |
| Origin lock | **Fyber prod only (decision 2026-11-12):** Cloudflare IPs or NSG plus a header check. s3r.ch prod: App Service `ip_restriction` default Deny plus header check F37 (verify the condition, [infra #741](https://github.com/FyberLabs/infra/issues/741)). hyperme.sh site: none found F38. Standard and TEST: not applicable, HAProxy is the perimeter and the TEST NSG is open by design F32. | 1 per Fyber prod app | GAP on hyperme.sh. Verify s3r.ch. |
| Forwarded-header normalization | **Standard and TEST (decision 2026-11-12): HAProxy.** Canonical HAProxy appends `X-Forwarded-For` with `option forwardfor` and sets proto and port, and it has no rule that removes client-supplied `X-Forwarded-For`, `X-Forwarded-Host` or `X-Real-IP` F98. `X-Tenant-ID` is a legitimate client header that the edge matches to the credential's tenant F01, so it stays. Fyber prod: Cloudflare sets its headers. No trusted-proxy setting was found in the service files read. | 1 target owner | WEAK. HAProxy replaces the three forwarding headers ([infra #937](https://github.com/FyberLabs/infra/issues/937)) and services add a trusted-proxy rule. |
| Authentication (who is calling) | Keycloak RS256 F25. auth-service session issuing F25. edge middleware F01 F02. gateway local JWT decode and live key recheck F08. api-keys-service F27. identity library F25 F60. plane agent auth for `hm_dev_`, `hm_site_`, `hm_gw_` F48 F49 F50. | 7 | DUPLICATED. Three separate verifiers of the same exchange JWT (edge, gateway, services via the identity library). |
| Session or token issuing | auth-service (tenant-session, host-setup, 900 s) F25. edge via identity library (API-key exchange, 300 s HS256) F25 F52. Keycloak F25. plane (`hm1.` tickets, device secrets, site tokens, gateway secret) F09 F48 F49 F50. s3r.ch app (SEA, SIWE) [s3r.ch #278](https://github.com/FyberLabs/s3r.ch/issues/278). | 5 | DUPLICATED. Five issuers, five signing secrets, five lifetimes. |
| Authorization | acl-service Casbin F58. user-service group membership. portal controls in controlplane-identity F25. api-keys purpose and scope F27. aiuditor policy and approvals F57. plane certification holds and grants F72. gateway ticket purpose check F09. | 7 | DUPLICATED. No single decision point. acl-service says "one fail-closed decision" but other services decide locally. |
| Tenant resolution | edge binds a request to a tenant F01. identity library tenant claim `https://spanopticon.dev/tenant_id` F25. controlplane-tenancy library writes and reads membership rows F60b and sets the transaction-local tenant variable F55. user-service. DB row-level security fed by `X-Tenant-ID`. gateway watches tenants and builds a cross-tenant renter key index F04. | 5 | DUPLICATED. Claim, header and DB setting can disagree. |
| Rate limiting | edge: default 600 requests per minute (`CPEDGE_RATE_LIMIT_PER_MINUTE`) plus a separate anonymous limit F26. gateway: 60 requests per lease per 60 s F04. acl-service: 240 checks per minute per tenant and user F58. Canonical HAProxy: no rate or stick rule F97 F98. Legacy `haproxy.cfg`: not read. | 3 found | WEAK at HAProxy only. The edge limit exists. The gateway and acl limits are process-local. Whether the edge limit is shared across replicas was not read. |
| Lease state | plane `leases` table (authoritative) F11. gateway ticket cache and run control F05. aiuditor contracts (`aiuditor.contract.*`) F62. self-use contract authority (docs only, repo not read). | 3 | DUPLICATED. "Contract" and "lease" are separate records with separate state machines and no shared key. Proposed scheduler reservations are backed by marketplace entitlements and add no fourth ledger (section 13.3). |
| Metering | gateway usage counters F70. plane delivered minutes F22. ai-service `tokens.used` F62. marketplace usage records. payment usage records. Proposed controlplane-accounting `usage.recorded` (reserved) F62. | 5 | DUPLICATED. Five metering writers, no common meter. Proposed fix: the neutral accounting design (section 13.4). Spine E meters (`token_digest_count`, `capacity_block`) not found in the org index. |
| Billing and settlement | payment-service F21 F22. plane frozen lease terms and take F12. marketplace-service billing checks. payments-access mock. (controlplane-billing repo not read.) | 4 | DUPLICATED. Take and fee values live in plane env (8 percent) and in the payments design (12 and 18 percent) F12 F13. |
| Pricing | hypermesh-pricing clearing rounds F56 F54. plane `HYPERMESH_TAKE_BPS_*` F12. Legacy orchestrator README text F57 is superseded for v1 by [orchestrator-v1-agent-routing.md](orchestrator-v1-agent-routing.md) (placement only, no host-market pricing). | 2 | DUPLICATED for plane take vs pricing service; orchestrator no longer claims host-market price in v1. |
| Payout | payment-service Connect transfer and weekly bank payout F13. plane payouts-due list F72. Stripe. | 3 | Split by design (plane records due, payment pays). Contract is the `payout.due` event, which is not in the registry F62. |
| Money and lease-confirmation state | payment-service `billing_records`, allocations and obligations, committed in one Postgres transaction with the outbox row F147 F149. plane lease `paid` to `starting` on the payment event F11. plane payout-due list F72. | 2 | **Decision (2026-11-12): ACID commit first, events derivative.** DUPLICATED and High where state follows an event: payout obligation from the plane outcome event (H8) and lease confirmation from `payment.succeeded` (H9). |
| Key custody | Key Vault (shared) F75. plane DB (gateway private key F07, legacy shared ticket key F09, removal open). host disk (WireGuard private key) F78. Stripe (provider keys). Keycloak realm. edge env (exchange secret) F52. | 6 | DUPLICATED. The two most sensitive keys live in env and in the plane database, outside Key Vault. |
| Config and secrets source | `config/environments/*.yaml` synced to GitHub secrets and Key Vault F76. VM `.env` rewritten by Ansible F34. docker secrets in owner Compose F53. per-service env. | 4 | DUPLICATED. Four sources for the same values across environments. |
| Event transport | **Decision (2026-11-12): PostgreSQL only, Option B.** Per-service outbox, then an authenticated HTTP relay, then the consumer's event_inbox, deduped by event id (F19, F20, F89). The shared `controlplane_events` log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). **Drift to remove:** Kafka on TEST F16b F83 F84 F85 F86. Service Bus in `terraform/panopticon/servicebus.tf` F16 F90, payment-service F87, acl-service docs F92. Any text that still treats the shared log as the production path D28. | 1 production shape, retired shared log, 2 drift | DECIDED. Converge READMEs and the registry on Option B and delete the drift (section 5.2). |
| Event registry | `schemas/registry.json` F62. READMEs in events and plane F14 F18. | 2 | DRIFTED. `payout.due` named in README, absent from registry. Versions and group names differ. Must converge on the owner outbox contract, Option B (section 5). |
| Datastore | **Decision: PostgreSQL for all service data.** Per service: one role and one schema on the shared Compose Postgres F89. Prod (decision 2026-11-12): Flexible Server with one database per service F93, which is off F42. **Not Postgres today:** Redis for SIWE challenges and in the TEST stack F82 F85 (remove, decision 2026-11-14). Kafka data directory F84. s3r.ch Gun graph and identity Blob F40. Process memory in the gateway F05. | 1 target, 3 stores to remove or confirm | GAP. Target server not deployed in prod. TEST is a single instance. Redis removal is tracked in [auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59) and [payment-service#97](https://github.com/hyperme-sh/payment-service/issues/97). |
| Safety screening and policy | gateway `safety.py`, `policy.py`, `classify.py`, `taxonomy.py` F59. aiuditor policy and admission F57. | 2 | DUPLICATED. Policy engine runs in the data plane and in the control plane. |
| Account closure and ledger | user-service account closure. gateway `account_closure.py`, `account_ledger.py` F59. | 2 | DUPLICATED. A data-plane process owns closure and ledger code. |
| TURN and relay | s3r.ch TURN VM F31. TEST VM coturn container F34. turn allocator (no deploy of its own) F30. Both coturn deployments terminate their own TLS under the named exception F101. | 3 | DUPLICATED. Two coturn deployments and one allocator that deploys neither. The TLS ownership is a named exception, not drift (section 3.1). |
| Host release and update distribution | plane release index and storage proxy F66 F72. host agent self-update F46. GHCR images. | 3 | Not assessed further. |
| Observability and health | per-service health routes. `service-health.yml`, `turn-media-probe.yml` workflows. TEST metrics collector in the gateway namespace F34. | 3 | Not assessed further. Not shown as a duplicate because the probes differ in scope. |
| Data retention and privacy | gateway `retained_privacy.py`, `history.py`, `training.py` F59. acl-service contact lanes F58. plane DB. | 3 | Data-plane process holds retention code. See weak layers. |

## 8. Fragility heat map

Ratings: High means one failure or one leak breaks payments, hosts or trust for every tenant. Med means a defect is contained to one service or one environment but is easy to hit. Low means cosmetic or already mitigated.

```mermaid
flowchart LR
  subgraph HIGH["High"]
    h1["H1 shared secrets that mint trust<br/>ticket key, gateway WG key, exchange secret"]
    h2["H2 gateway: one process, memory state,<br/>holds policy code"]
    h3["H3 TEST plane: one VM,<br/>disk created empty, open ingress"]
    h4["H4 live dependency on archived panopticon"]
    h5["H5 Kafka and Service Bus drift,<br/>registry and README must converge on the owner outbox (Option B)"]
    h6["H6 payment-service: money path,<br/>six in-process loops, CI disabled"]
    h7["H7 Postgres concentration risk:<br/>shared instance and schema, single TEST instance, no backup vault"]
    h8["H8 payout obligation created from<br/>a delivered plane outcome event"]
    h9["H9 lease paid to starting follows<br/>the payment.succeeded event"]
  end
  subgraph MED["Medium"]
    m1["M1 plane monolith"]
    m2["M2 tenant and key checks repeated"]
    m3["M3 no rate limit at HAProxy"]
    m4["M4 TURN: two coturn deploys,<br/>allocator deploys neither"]
    m5["M5 acl-service mixed duties"]
    m6["M6 credential and event name drift"]
    m7["M7 take and fee drift"]
    m8["M8 Fyber prod origin lock: hyperme.sh none, s3r.ch verify"]
    m9["M9 one CI deploy lane"]
    m10["M10 Ubuntu on TEST VM and host agent vs roadmap gap 6"]
    m11["M11 TEST deploy logic lives in large scripts,<br/>two stack generations"]
    m12["M12 TLS terminators beyond the decided edge<br/>and the coturn exception"]
    m13["M13 forwarded headers not normalized by HAProxy"]
    m14["M14 coturn exposed directly:<br/>firewall hardening gaps"]
    m15["M15 stablecoin and onramp code and docs<br/>against USD-only v0"]
    m16["M16 s3r.ch Worker deploy policy<br/>four Workers stay<br/>canary, rollback, channel tags"]
  end
  subgraph LOW["Low"]
    l1["L1 edge access events best effort"]
    l2["L2 oracles default mock upstream"]
    l3["L3 Redis SIWE store: drift to remove,<br/>moves to the Auth Postgres"]
  end
  h1 --- h2
  h2 --- h3
  h3 --- h4
  h5 --- h6
  h6 --- h7
  h7 --- h8
  h8 --- h9
  m12 --- m13
  m13 --- m14
  m14 --- m15
  m15 --- m16
  classDef high fill:#fdd,stroke:#c00
  classDef med fill:#ffe8b3,stroke:#d80
  classDef low fill:#ffffcc,stroke:#aa0
  class h1,h2,h3,h4,h5,h6,h7,h8,h9 high
  class m1,m2,m3,m4,m5,m6,m7,m8,m9,m10,m11,m12,m13,m14,m15,m16 med
  class l1,l2,l3 low
```

| ID | Rating | Finding | Type of fragility | Source (finding rows) |
|---|---|---|---|---|
| H1 | High | Three secrets let one component act as another. (a) The legacy `hm1.` ticket key is shared by the plane and the gateway, so a gateway compromise can mint tickets for any lease. Open: Ed25519 signing has shipped, but legacy shared-key verification stays in code until [ticket#36](https://github.com/hyperme-sh/ticket/issues/36), [gateway#109](https://github.com/hyperme-sh/gateway/issues/109) and [plane#346](https://github.com/hyperme-sh/plane/issues/346) land. Decision 16 sets Ed25519 only as the target. A development fallback key exists and the local Compose file sets the flag that enables it. (b) The control plane stores the gateway WireGuard private key and serves it on the tunnel pull. (c) The API-key exchange secret and the api-keys internal token sit in edge config. Eight or more separate shared secrets exist across the services. | shared secrets, key custody outside Key Vault | F07 F09 F10 F52 F53 |
| H2 | High | `hypermesh-gateway` is one process. Run control, caller sessions, ticket cache, WireGuard peers and rate counters are in memory, so a restart drops them and a second replica does not see them. The paid chat path has no standby (the gateway-controller pair is `default = null`). The same process also carries verbs, safety, classification, account closure, ledger, training and retained-privacy modules. | single point of failure, cross-layer reach-in | F04 F05 F43 F59 F70 |
| H3 | High | The TEST plane is one Ubuntu VM carrying the whole 21-container stack and PostgreSQL. The data disk is created empty and rebuilt blank on every apply. The Azure VM backup vault was removed from `main` ([infra #114](https://github.com/FyberLabs/infra/pull/114)). Database dump and restore-check timers exist on the VM (`panopticon-pg-backup.timer`, `panopticon-pg-restore-check.timer`), and their offsite target was not read. NSG allows 80, 443, 51820, 3478 and the TURN relay range from `0.0.0.0/0`. | single point of failure, data durability | F32 F34 F35 F81 |
| H4 | High | TEST still clones `FyberLabs/panopticon` (`deploy/test`) for its Compose files. The README says panopticon CI force-advances that branch as the last step of its deployable check, so with the repo archived the branch can no longer advance and TEST's clone ref is stuck on the last commit, pricing releases open pull requests against the panopticon Compose, `multi-plane-spine.md` points at the archived repo as source of truth, and the panopticon-test README still names `FyberLabs/panopticon` (`apps/panopticon`) as the control plane. The repo is archived, so none of these can receive a normal fix. | hidden coupling to a retired repo | F33 F54 F63 |
| H5 | High | **Concrete drift against the Postgres-only decision.** Code and config still reference Kafka and Service Bus: the TEST refresh script writes `KAFKA_BOOTSTRAP_SERVERS=kafka:19092`, startup creates a Kafka data directory, the VM sizing text and rollback list name Kafka (F83 to F86). The infra scaffold has a Service Bus topic, one subscription and a connection-string secret (F16, F90). payment-service still has a Service Bus publisher branch (F87) and the deployment doc lists an acl-service Service Bus package path (F92). The event registry and READMEs must converge on one Postgres owner outbox contract, Option B (decision 2026-11-12). Text that treats the shared log as the production path is drift (D28). The registry and READMEs disagree today: `payout.due` is in the README and missing from the registry, `payment.succeeded` is v1 in READMEs and v3 or v4 in the registry, and the payment consumer group name differs (F62, F14, F18). | drift to remove, no single delivery contract | F14 F16 F16b F18 F62 F83 F84 F85 F86 F87 F90 F92 |
| H6 | High | The money service runs six background loops (Connect transfers, refunds, tax recording, side-effect sweep, postal prune, daily event prune) inside the web process, so every replica contends and a web restart interrupts settlement work. It imports the historical `api.*` names. Its package workflow has Actions disabled and container builds, row-level security and real provider integration are not qualified. Idempotency of Stripe webhook handling was not verified. | no-retry or unverified idempotency on a money path, untested layers | F21 F23 F24 |
| H7 | High | **Postgres is now the concentration risk.** All service data and all events sit in it. (a) TEST has one PostgreSQL instance on one VM (F32). (b) The Compose test shares one Postgres with a schema and role per service, so one server holds every service (F89). The production proposal keeps one logical database per service but says sharing a server is a capacity and failure-domain choice (F93). (c) The TEST data disk is created empty and rebuilt blank on every apply, and the Azure VM backup vault was removed (infra #114). Dump and restore-check timers exist and their offsite target was not read (F35, F81). (d) Production has no Postgres: the Flexible Server is off, so there is no restore rehearsal for the RPO 4 hours and RTO 2 hours targets (F42, F94, F96). (e) Events share fate with data: an outbox backlog or a full disk stops state and events together. | single point of failure, shared failure domain, backups | F32 F35 F42 F81 F89 F93 F94 F96 |
| H8 | High | **Money state is derived from an event (decision 2026-11-12: no financial state may depend on an event).** payment-service creates the payout allocation and the payout obligation from the plane's `hypermesh.lease.outcome.v1` event, delivered over HTTP to `POST /payments/internal/lease-outcomes` (F147, F148). The write is one idempotent Postgres transaction under a billing-record row lock, and it rejects an outcome whose delivered amount differs from the payment-owned settled amount. It is still derived from the relayed event, so a lost or late delivery leaves no obligation and no payout. The take rates 1200 and 1800 basis points are hard-coded in the same function and must come from one config source (D1), tracked on [payment-service #71](https://github.com/hyperme-sh/payment-service/issues/71) and [plane #97](https://github.com/hyperme-sh/hypermesh-plane/issues/97). Filed for the obligation: [payment-service #71](https://github.com/hyperme-sh/payment-service/issues/71). | money state depends on event delivery, rates hard-coded | F147 F148 F20 |
| H9 | High | **Lease-contract confirmation follows an event.** The plane README says the lease moves `paid` to `starting` on the payment event (F11), so the lease contract confirms when `payment.succeeded` is delivered, not from a committed read. The payment side already commits the payment and the outbox row together (F149). Unverified in code: the plane handler was not read, so the rating rests on the README. Filed: [plane #100](https://github.com/hyperme-sh/hypermesh-plane/issues/100). | lease confirmation depends on event delivery, unverified in code | F11 F149 F14 |
| M1 | Med | `hypermesh-service` holds host fleet, certification, leases, tickets, site tokens, auditor tickets, grants, payouts-due and release index in one deployable and one migration lineage. controlplane-db also keeps a frozen mixed migration chain that other services extend. | too many responsibilities in one service, shared migration lineage | F72 F11 F61 |
| M2 | Med | API keys are validated at the edge, rechecked by the gateway on every cached-key expiry, and the identity library decodes the exchange JWT again in services. The gateway key index crosses tenants. Tenant is set by claim, header and DB setting. | hidden coupling, repeated checks | F01 F08 F25 |
| M3 | Med | The edge already limits requests: default 600 per minute plus a separate anonymous limit (F26). The gap is HAProxy: the canonical config has no rate or stick rule (F97, F98) and the legacy `haproxy.cfg` was not read. Other limits found are per lease at the gateway (60 in 60 s) and per tenant and user at acl-service (240 per minute). Whether the edge limit is shared across replicas was not read. | missing control at the HAProxy layer | F26 F04 F58 F97 F98 |
| M4 | Med | Two coturn deployments (TEST VM container and the s3r.ch TURN VM) and an allocator whose README says it does not deploy coturn, so neither deployment has an owner in the allocator repo. `turn` has no root Dockerfile in the listing. The s3r.ch TURN host is outside the converge workflows and is run by hand, so it gets no automated patching. | duplicated deploy, orphan service, no automated converge | F30 F31 F34 F107 |
| M5 | Med | acl-service stores Casbin tenant policy, SociACL witness, share, recovery and keyring state, and contact-lane ciphertext queues. See [SociACL #156](https://github.com/FyberLabs/SociACL/issues/156). | three duties, one datastore | F58 |
| M6 | Med | `hm_rtr_` is in docs and in the host deny-list while code uses `hm_gw_`. `payment.succeeded` is v1 in READMEs, v3 existing and v4 reserved in the registry. | naming drift | F47 F50 F51 F62 |
| M7 | Med | Take is 8 percent after Stripe in plane env and 12 percent hourly and 18 percent per-token in the payments design. payment-service hard-codes 1200 and 1800 basis points (D1). The single-source requirement is tracked on [payment-service #71](https://github.com/hyperme-sh/payment-service/issues/71) and [plane #97](https://github.com/hyperme-sh/hypermesh-plane/issues/97). | money configuration drift | F12 F13 |
| M8 | Med | Fyber prod origin lock (decision 2026-11-12: Cloudflare IPs or NSG plus a header check, tied to [infra #741](https://github.com/FyberLabs/infra/issues/741), closed). s3r.ch prod has default Deny plus a header check and the header condition still needs verifying. hyperme.sh has no `ip_restriction` block ([infra #939](https://github.com/FyberLabs/infra/issues/939)). The Container Apps prod plane has no origin lock yet because nothing is deployed there (table in section 6). Standard and TEST need no origin lock because HAProxy is their perimeter. | gap on one Fyber prod app, one to verify, one Proposed | F37 F38 F41 F103 |
| M9 | Med | Terraform, Ansible and release reconcile are serialised in one `deploy` concurrency group on self-hosted runners with `queue: max`. A stuck apply blocks every release. | single lane | F44 F45 |
| M10 | Med | The TEST VM image is Ubuntu 24.04 and the host agent README says it requires Ubuntu (F32, F69). Production roadmap gap 6 says hosts in this build are Debian or Arch-family, container images are Alpine or Debian, and Ubuntu is outside that set for new images (F143). Gap 6 keeps the JetPack flash notes for the guided hardware classes as written: that NVIDIA image is Ubuntu-based, so Ubuntu on customer hosts through that flash is a stated exception. Internal VMs and new images are outside the set and gap 6 names no exception for them. | policy drift, one stated exception | F32 F69 F143 |
| M11 | Med | TEST deploy and reconcile logic is in very large scripts under `terraform/panopticon-test/files/`: `refresh-test.sh` (80 KB), `canonical-generation.py` (70 KB), `plane-reconcile.py` (66 KB), `plane-channel.py` (23 KB). A second "canonical generation" stack (`docker-compose.canonical-gateway.yaml`, `canonical-haproxy.cfg`) sits beside the legacy `docker-compose.test.yaml` stack. Section 2.1 draws the legacy stack. | hidden coupling, logic outside any service test suite | F80 |
| M12 | Med | TLS is terminated in more places than the decided edge and the coturn exception: per-service uvicorn TLS in owner Compose, App Service own TLS for portal.test, and a second HAProxy generation. Each extra terminator is a certificate to renew and a place where plaintext assumptions differ. | extra certificate owners | F36 F39 F80 F104 |
| M13 | Med | HAProxy is the forwarded-header owner for standard deployments. The canonical config appends `X-Forwarded-For` and sets proto and port but does not replace a client-supplied `X-Forwarded-For`, `X-Forwarded-Host` or `X-Real-IP`. `X-Tenant-ID` is not stripped and should not be: the s3r.ch calls and the API contract send it on purpose and the edge requires it to match the credential's tenant (F01). No trusted-proxy rule was found in services. | spoofable client address headers if services trust them | F98 F01 |
| M14 | Med | coturn is a named exception: it terminates its own TLS and is exposed directly. The protections listed in the decision are only partly visible in the files read. NSGs restrict to the TURN, TURNS, relay and certbot ports. The s3r.ch NSG has a Deny rule and SSH from allowed CIDRs only, and credentials come from the allocate service with an HMAC secret. Not found: a host firewall, rate or allocation limits, and the credential lifetime value. Port 80 on the s3r.ch VM stays open for certbot, and the TEST NSG is shared with non-TURN ports. | exposed service, hardening gaps | F31 F32 F34 F105 F106 F107 F108 F109 F110 |
| M15 | Med | **Stablecoin and onramp code and docs against the USD-only v0 decision.** [docs #511](https://github.com/hyperme-sh/hypermesh-docs/pull/511) marks USDC and stablecoin as post-v0 across the docs. Stablecoin checkout and the USDC config are off by default in code. The payments page says renters pay in USDC on Base (F74) and refunds return as stablecoin (F73). The payments design is `payments-usdc-onramp.md` (F13). payment-service carries `onramp.py` and a `usdc_config.py` guard whose message still says to use Stripe stablecoin payments (F150, F151). The onramp creation is gated off by an environment flag and the self-custody switch refuses to start when enabled. The `payments/usdc/lease-payments` route name (F22) and `net_usdc_atoms` (F152) are a v0 go-live blocker on [payment-service #73](https://github.com/hyperme-sh/payment-service/issues/73), which makes `net_usdc_atoms` and `host_wallet` nullable for USD and Connect obligations. Companions: [plane #102](https://github.com/hyperme-sh/hypermesh-plane/issues/102) moves to `/payments/usd/lease-payments` with USD as the default currency, [billing #31](https://github.com/hyperme-sh/controlplane-billing/issues/31) adds the checkout URL and status, and [portal #113](https://github.com/hyperme-sh/controlplane-portal/issues/113) adds the Pay button and return URL. | scope drift on the route name and stored atoms | F13 F22 F73 F74 F150 F151 F152 |
| M16 | Med | **Deploy-policy gap for the four s3r.ch Cloudflare Workers, which stay.** There is no decision against Workers. s3r.ch runs four Workers (pages and peer, prod and test) for public pages and the peer paths (F153). The decision is only that Azure compute does not migrate to Workers. The gap is canary and rollback coverage, and moving prod static Worker publishing onto channel tags ([infra #949](https://github.com/FyberLabs/infra/issues/949)). | deploy-policy gap | F153 F103 |
| L1 | Low | Edge access events to the inbox are best effort and bounded. | loss accepted by design | F67 |
| L2 | Low | oracles keep no state and default to a mock upstream. | stub in a live path | F29 |
| L3 | Low | auth-service keeps SIWE challenges in Redis today. Decision 2026-11-14: Redis is no longer a named exception and the challenges move to the Auth service's Postgres ([auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59)); until that merges the Redis store is drift to remove. A missing store or a Redis error refuses the bind (fails closed), and the Postgres store keeps that behavior. | extra datastore, to remove | F82 F85 |

### 8.1 Weak layers

1. **Data plane carries control-plane policy.** `hypermesh-gateway` holds verbs (52 KB), safety (43 KB), routes (45 KB), account closure, ledger, retained privacy and training modules next to the ticket check (F59). The ticket check is the only job the layer needs.
2. **No single authorization decision point.** Seven components authorize (section 7). A new service has no rule for which one to ask.
3. **Event layer: drift against one owner-outbox contract, and money state that follows events.** Decision (2026-11-12): Option B is a per-service outbox, an authenticated HTTP relay and the consumer's event_inbox. The shared log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). Today Kafka and Service Bus references remain in infra and code (F83 to F87), code and READMEs still name the shared log (F14, F19), and the registry and READMEs disagree on names, versions and consumer groups (F62). Nothing stops a service from picking its own path. Two money paths also derive state from an event, against the ACID-first rule: the payout obligation (H8) and lease confirmation (H9).
4. **Perimeter layer: more than one TLS owner per profile.** Decision: HAProxy for TEST and standard deployments, Cloudflare for Fyber prod only, and coturn as the one named exception. Found: three extra terminators (per-service TLS, App Service on portal.test, a second HAProxy generation, F36 F39 F80), no forwarded-header strip in HAProxy (F98), no rate limit at HAProxy (F97), and no origin lock on hyperme.sh (F38). The coturn exception is only partly protected: no host firewall, rate or allocation limits found (M14).
5. **Config and secrets layer has four sources.** One source of truth is needed before production exists (section 7).
6. **Test coverage on the money layer.** Payment CI is disabled pending qualification (F24).
7. **Datastore layer has no production instance and no tested restore.** Production is a Flexible Server with one database per service (decision 2026-11-12). PostgreSQL is the only store for data and events; Redis is dropped (decision 2026-11-14) and the remaining exceptions are VictoriaMetrics with VictoriaLogs and coturn. TEST is one instance with a disk rebuilt blank, and the production server is off (H7).

### 8.2 Duplicated responsibilities, short list

Authentication, session issuing, authorization, tenant resolution, lease and contract state, metering, billing and take, pricing, key custody, config source, safety policy, account closure, TURN. Settled by decision, with drift to remove: TLS termination (one owner per profile), event transport (Option B owner outbox) and datastore (Postgres only), and money state (ACID commit first, events derivative). Rows in section 7.

## 9. Drift register: docs against code

| ID | Doc says | Code or config says | Draw |
|---|---|---|---|
| D1 | Payments design: 12 percent hourly, 18 percent certified per-token (F13) | Plane README: `HYPERMESH_TAKE_BPS_P1/P2` default 800 (F12). payment-service `apply_lease_outcome` hard-codes 1200 and 1800 (F147) | one config source, tracked on [payment-service #71](https://github.com/hyperme-sh/payment-service/issues/71) and [plane #97](https://github.com/hyperme-sh/hypermesh-plane/issues/97) |
| D2 | Events and plane READMEs: `payment.succeeded.v1` (F14, F18) | Registry: v3 existing, v4 reserved (F62) | registry |
| D3 | `customer-interfaces.md` and `scale-wiring.md`: router credential `hm_rtr_` (F51) | Plane and gateway: `hm_gw_` (F50) | code |
| D4 | Roadmap row: Postgres outbox default, Kafka dropped (F15, F88). Decision 2026-11-12: PostgreSQL for all data and events, no Kafka, no Service Bus. Event shape decided as Option B | TEST refresh writes `KAFKA_BOOTSTRAP_SERVERS` and the README says the test plane uses Kafka (F83 to F86, F16b). Plane README names the shared table as default (F14). The scaffold has Service Bus (F16) | target: per-service owner outbox plus HTTP relay. Kafka and Service Bus drawn as drift to remove |
| D5 | Older roadmap row: public edge on Cloudflare. Decision 2026-11-12: HAProxy is the TLS edge for TEST and standard Compose or Helm, Cloudflare for Fyber prod only | TEST records are DNS-only and HAProxy is the edge (F34, F39, F97). Fyber prod apps are behind Cloudflare (F103). The roadmap text still says Cloudflare for the public edge (F15 file) | target: two profiles. Update the roadmap |
| D6 | Production roadmap gap 6: hosts are Debian or Arch-family, images are Alpine or Debian, Ubuntu is outside the set for new images. JetPack flash notes stay as written (F143) | TEST VM Ubuntu 24.04. Host agent README requires Ubuntu (F32, F69) | code. JetPack flash is the stated exception |
| D7 | `multi-plane-spine.md` in hypermesh-docs is the spine entry | It is a stub that cites the archived panopticon repo (F63) | stub |
| D8 | Plane README pins pricing image under `ghcr.io/fyberlabs/` | Repo is `hyperme-sh/hypermesh-pricing` (F54) | repo |
| D9 | Events README: payment group `payment-service-controlplane-events`, event `hypermesh.payout.due.v1` | Registry: group `payment-service-lease-outcomes`, no `payout.due` entry (F62) | registry |
| D10 | Infra README sketches an NSG allow for Service Bus on the production plane | The environment has no NIC and no NSG (F41), and Service Bus is now drift to remove (F90) | delete with the Service Bus resources |
| D11 | panopticon-test README: "Control plane: FyberLabs/panopticon (apps/panopticon)" | That repository is archived and is not a production release source (F17, F33) | config |
| D12 | Brief: s3r.ch runs its service APIs in its own spanopticon tenant | oracles and payments-access READMEs say the marketplace tenant. Only `API_KEYS_ORACLES_TENANT_ID` is an s3r.ch hook (F28, F29) | code |
| D13 | Registry owner of `hypermesh.lease.outcome.v1` is `hypermesh-plane` | Other hypermesh events use owner `hypermesh` (F62) | registry |
| D14 | Cleanup roadmap: no Kafka service in the Compose file (F88) | TEST VM still has Kafka: bootstrap env var, data directory, sizing text, rollback list (F83 to F86) | code, as drift |
| D15 | Infra README: Service Bus is a future option. Deployment doc: acl-service has an optional package path (F90, F92) | `servicebus.tf` creates the namespace, topic and subscription. payment-service has a publisher branch (F16, F87) | code, as drift |
| D16 | Standard deployments: HAProxy is the TLS edge, services behind it get plain transport | Owner Compose services each serve TLS with a private CA (F36, F104) | code, as drift |
| D17 | Standard deployments: HAProxy is the TLS edge | portal.test is an App Service with its own TLS on a DNS-only record (F39) | code, as drift |
| D18 | One HAProxy config | `haproxy.cfg` and `canonical-haproxy.cfg` both exist in `terraform/panopticon-test/files/` (F80) | canonical |
| D19 | HAProxy owns the forwarded-header normalization services trust | Canonical config appends `X-Forwarded-For` and sets proto and port. It strips nothing (F98) | code, as weak |
| D20 | PostgreSQL for all service data | s3r.ch Gun graph and identity Blob container (F40) | open: confirm scope with s3r.ch owners |
| D21 | Prod datastore is a private Flexible Server, one logical database per service (F93, F94) | `enable_postgresql` is false, count 0 (F42) | code. Gap in the heat map (H7) |
| D22 | Public Compose or Helm bundle with HAProxy in front | No public Compose or Helm chart. Generated manifest has no ingress. Chart planned for v1 (F100) | code |
| D23 | Production roadmap gap 3: an approved release selects an image by immutable digest (F77) | Owner rules, staged promotion design and infra daily-tag issue: services follow version or minor channel tags, digest verifies only (F132, F68, F65). s3r.ch reconciler and repo-access production still select by digest (F65) | channel tags. Reword gap 3 |
| D24 | Spanopticon README: the generator takes an image by immutable digest (F140) | Versioned roadmap: the 2026-11-12 audit found `scripts/new_plane.py` still rejecting tags (F144). `spanopticon#74` (closed) adds tag acceptance for the configured registry (F145). Which version is on main was not checked | channel tags. Update the README |
| D25 | Production roadmap and staged promotion design: a daily job cuts the next stable patch tag | `release-reconcile.yml` runs every 15 minutes and there is no daily tagger yet ([infra #886](https://github.com/FyberLabs/infra/issues/886) is open) (F64, F65) | code |
| D26 | Daily-tag model: every merge deploys TEST and production follows a tag | Per infra #886 (checked 2026-11-12): hyperme.sh, brewnix.com and one managed customer site deploy production on every merge to `main`, and the repo-access production path deploys a digest pin (F65) | code, as drift |
| D27 | Docs name Service Bus or Kafka as the event bus: `scale-wiring.md`, `panopticon-control-plane.md`, `analytics.md`, `product-design.md`, `jobs-and-loaders.md`, `router-door.md`, `public-bundle/control-plane.md` (F125 to F131) | Direction: PostgreSQL only. Infra, plane and payment-service also carry Service Bus or Kafka (F111 to F124, section 5.2) | target: Postgres outbox. Align the docs ([docs #507](https://github.com/hyperme-sh/hypermesh-docs/issues/507)) |
| D28 | Decision (2026-11-12): Option B. Per-service outbox, authenticated HTTP relay, consumer event_inbox deduped by event id. The shared `controlplane_events` log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)) | Plane README names `controlplane_events` as the default bus (F14). Events README leads with the shared-log API (F18). The registry names no delivery shape (F62) | target: Option B. Retire the shared log and converge READMEs and registry ([controlplane-events #44](https://github.com/hyperme-sh/controlplane-events/issues/44), [docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). The payment deposit outbox and owner Compose already use the owner outbox (F20, F149) |
| D29 | Decision (2026-11-12): money state commits only in the owning service's ACID transaction. Events go per-service outbox, then an authenticated HTTP relay, then the consumer's event_inbox, deduped by event id | `apply_lease_outcome` creates the payout allocation and obligation from the delivered plane outcome event (F147, F148). The plane README moves the lease `paid` to `starting` on the payment event (F11) | Decision (2026-11-12), follow-up 22. High until the code matches: [payment-service #71](https://github.com/hyperme-sh/payment-service/issues/71), [plane #100](https://github.com/hyperme-sh/hypermesh-plane/issues/100) |
| D30 | Decision 2026-11-12: v0 checkout is USD only through Stripe, and the stablecoin renter method is out of v0. [docs #511](https://github.com/hyperme-sh/hypermesh-docs/pull/511) marks USDC and stablecoin as post-v0 across the docs. Stablecoin checkout and the USDC config are off by default in code | Payments page says USDC on Base and stablecoin refunds (F73, F74). Plane route `payments/usdc/lease-payments` (F22). Design `payments-usdc-onramp.md` (F13). payment-service `onramp.py`, `usdc_config.py`, `net_usdc_atoms` (F150, F151, F152) | USD checkout and Connect payouts. The route name and `net_usdc_atoms` are a v0 go-live blocker on [payment-service #73](https://github.com/hyperme-sh/payment-service/issues/73), which makes `net_usdc_atoms` and `host_wallet` nullable for USD and Connect obligations. Companions: [plane #102](https://github.com/hyperme-sh/hypermesh-plane/issues/102), [billing #31](https://github.com/hyperme-sh/controlplane-billing/issues/31), [portal #113](https://github.com/hyperme-sh/controlplane-portal/issues/113) (M15) |
| D31 | Decision 2026-11-12: Cloudflare stays the edge in front of Azure compute. Azure compute does not migrate to Workers. s3r.ch's four Workers (pages and peer, prod and test) stay | `terraform/s3rch` declares `cloudflare_workers_route` and Worker scripts for the peer paths and static pages (F153). Prod static Worker publishing is still outside channel tags | deploy-policy gap, not drift (M16, [infra #949](https://github.com/FyberLabs/infra/issues/949)) |

### 9.1 Spine A to F: status in hypermesh-docs

`multi-plane-spine.md` was a stub that cited the archived `FyberLabs/panopticon` when this review was written. It now carries the status of each item and the owner repository (update 2026-11-12, [docs #508](https://github.com/hyperme-sh/hypermesh-docs/issues/508)). The table below is the review-time mapping to what the code showed.

| Spine item | Code today | Marking |
|---|---|---|
| A multi-plane association | plane role field exists (`0018_plane_role`: host or router or plane), no association service | Proposed |
| B exclusive lease writer, one WireGuard peer per host | plane allocates the host peer and reuses it on later leases F72 | partly built |
| C s3r.ch catalog (TURN, oracles, payments) | turn, oracles, payments-access exist as services F28 F29 F30 | built, mock-backed |
| D portable contract and signed handoff | aiuditor `contract.*` v2 events, self-use contract authority (docs). No handoff code found | Proposed |
| E settlement meters | `wall_time` and `capacity_block` are in the contract authority and the plane (update 2026-11-12). `token_digest_count` and `prompt_digest_count` not found | partly built |
| F doc home | status page in hypermesh-docs (update 2026-11-12) | built |

### 9.2 Named exceptions (decisions 2026-11-12 and 2026-11-14, not drift)

| ID | Rule it departs from | Exception | Conditions | Source |
|---|---|---|---|---|
| E1 | PostgreSQL for all service data | VictoriaMetrics and VictoriaLogs for metrics and logs, on one small VM (decision 2026-11-14; this replaces the 2026-11-12 Redis exception, which is withdrawn) | metrics and logs only, never in the main Postgres; crash data goes through GlitchTip on Postgres; locally redundant disk, retention settings and daily snapshots; rebuildable from scrape and log shipping; standby monitoring from the v1 standby slice | [infra#1069](https://github.com/FyberLabs/infra/issues/1069), [infra#1316](https://github.com/FyberLabs/infra/issues/1316) |
| E2 | HAProxy or Cloudflare is the only TLS edge | coturn terminates its own TLS and is exposed directly (TURN, TURNS, relay) | NSG and host firewall limited to the TURN, TURNS and relay ranges, no public management or admin ports, rate and allocation limits, short-lived credentials from the allocate service. Follow-up: firewall hardening (M14) | F31, F101, F105 to F110 |

## 10. Findings table

Paths use `owner/repo:path`. The snippet is a quoted fragment from the file that proves the row. Type is `code`, `config`, `README` or `issue` (an issue or pull request body).

| ID | Claim | Type | Path | Snippet |
|---|---|---|---|---|
| F01 | Edge exchanges an API key for a short-lived bearer | README | `hyperme-sh/controlplane-edge:README.md` | `` An API key is validated at `CPEDGE_API_KEYS_SERVICE_URL`, exchanged for a short-lived signed bearer, and removed `` |
| F02 | Edge rejects a request carrying both credential headers | README | `hyperme-sh/controlplane-edge:README.md` | `A request that carries both is rejected before either value is checked.` |
| F03 | Chat traffic is not routed through the edge | README | `hyperme-sh/controlplane-edge:README.md` | `` Renters send paid prompts to `hypermesh-gateway` on its own hostname. `` |
| F04 | Gateway pulls tickets and tunnels on a timer and applies WireGuard peers | README | `hyperme-sh/hypermesh-gateway:README.md` | `` applies one WireGuard peer per host on interface `wg-hm` `` |
| F05 | Gateway state is local to one process | README | `hyperme-sh/hypermesh-gateway:README.md` | `State is local to this gateway process` |
| F06 | Gateway refreshes assignments on a timer | README | `hyperme-sh/hypermesh-gateway:README.md` | `HYPERMESH_ASSIGNMENT_REFRESH_S` |
| F07 | Control plane stores the gateway private key in the tunnel record | README | `hyperme-sh/hypermesh-gateway:README.md` | `stores the tunnel (gateway private key, host public key, overlay address, public endpoint)` |
| F08 | Gateway rechecks API keys live and caches the result | README | `hyperme-sh/hypermesh-gateway:README.md` | `cached for the key TTL` |
| F09 | Ticket was signed with one symmetric key shared by issuer and gateway (open: decision 16 sets Ed25519 only; legacy key removal tracked in ticket#36) | README | `hyperme-sh/hypermesh-ticket:README.md` | the gateway verified with the same symmetric key the issuer signed with |
| F10 | Compose sets a flag that enables an in-source ticket key fallback | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | an in-source fallback key could issue and verify tickets |
| F11 | Lease moves paid to starting on the payment event | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `` moves the lease `paid` → `starting` `` |
| F12 | Plane take default is 800 basis points | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `default to 800` |
| F13 | Payments design states 12 and 18 percent and default-off live transfers | README | `hyperme-sh/hypermesh-docs:design/payments-usdc-onramp.md` | `Live transfers remain default-off and require written counsel approval.` |
| F14 | Plane README names the shared Postgres table as default bus (drift against Option B) | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `controlplane_events` |
| F15 | Roadmap row names the claimed outbox as default | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `Default bus is the Postgres outbox` |
| F16 | Service Bus scaffold, one subscription, 10 deliveries (drift to remove) | config | `FyberLabs/infra:terraform/panopticon/servicebus.tf` | `max_delivery_count = 10` |
| F16b | TEST plane uses Kafka (drift to remove) | README | `FyberLabs/infra:terraform/panopticon/README.md` | `The deployed test plane uses Kafka.` |
| F17 | Deployed environment is test only | README | `FyberLabs/infra:terraform/panopticon/README.md` | `the deployed environment is test-only` |
| F18 | Events registry and shared-log API | README | `hyperme-sh/controlplane-events:README.md` | `publish_in_session` |
| F19 | Outbox relay acknowledges only after the HTTP send succeeds | README | `hyperme-sh/controlplane-events:README.md` | `relay_batch` |
| F20 | Owner Compose relays plane and payment events over HTTP | config | `FyberLabs/infra:terraform/panopticon-test/owner-compose/compose.yaml` | `http_inbox` |
| F21 | Payment web process starts six background tasks | code | `hyperme-sh/payment-service:src/payment_service/app.py` | `asyncio.create_task(_sweep_connect_transfers(dispatch))` |
| F22 | Lease payment goes through a route named for USDC (v0 is USD, route name is drift) | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `POST /api/v1/payments/usdc/lease-payments` |
| F23 | Payment imports the historical api.* names | code | `hyperme-sh/payment-service:src/payment_service/app.py` | `api.infrastructure.messaging` |
| F24 | Payment CI is disabled pending qualification | README | `hyperme-sh/payment-service:README.md` | `Actions remains disabled pending credential and runner-policy qualification` |
| F25 | Identity issuers and lifetimes | README | `hyperme-sh/controlplane-identity:README.md` | `tenant-session` |
| F26 | Edge has a default request rate limit and a separate anonymous limit | README | `hyperme-sh/controlplane-edge:README.md` | `` Gateway defaults include `CPEDGE_RATE_LIMIT_PER_MINUTE=600` `` |
| F27 | API keys stored hashed, purposes | README | `hyperme-sh/api-keys-service:README.md` | `bcrypt` |
| F28 | API-keys has an oracles tenant hook | README | `hyperme-sh/api-keys-service:README.md` | `API_KEYS_ORACLES_TENANT_ID` |
| F29 | Oracles are stateless and default to a mock upstream | README | `hyperme-sh/oracles:README.md` | `no persistent state` |
| F30 | Turn allocator does not run coturn | README | `hyperme-sh/turn:README.md` | `does not deploy` |
| F31 | s3r.ch TURN VM | config | `FyberLabs/infra:terraform/s3rch/turn_server.tf` | `turn` |
| F32 | TEST VM NSG and image | config | `FyberLabs/infra:terraform/panopticon-test/main.tf` | `0.0.0.0/0` |
| F33 | TEST VM checks out the archived panopticon repo | README | `FyberLabs/infra:terraform/panopticon-test/README.md` | `PANOPTICON_GIT_REF` |
| F34 | HAProxy terminates TLS for api, chat and auth | README | `FyberLabs/infra:terraform/panopticon-test/README.md` | `HAProxy-only` |
| F35 | Data disk is created empty | README | `FyberLabs/infra:terraform/panopticon-test/README.md` | `rebuilt blank` |
| F36 | Owner Compose serves TLS in each service | config | `FyberLabs/infra:terraform/panopticon-test/owner-compose/compose.yaml` | `ssl-keyfile` |
| F37 | s3r.ch prod origin lock | config | `FyberLabs/infra:terraform/s3rch/main.tf` | `x_azure_fdid` |
| F38 | hyperme.sh web app block | config | `FyberLabs/infra:terraform/hyperme/main.tf` | `azurerm_linux_web_app` |
| F39 | portal.test is DNS-only | README | `FyberLabs/infra:terraform/panopticon-test/README.md` | `proxied = false` |
| F40 | s3r.ch Squad pilot storage, to delete (decision 17) | config | `FyberLabs/infra:terraform/s3rch/squad_pilot.tf` | `squad_pilot` |
| F41 | Production scaffold: Container Apps environment | config | `FyberLabs/infra:terraform/panopticon/main.tf` | `azurerm_container_app_environment` |
| F42 | Postgres Flexible Server is off | config | `FyberLabs/infra:terraform/panopticon/postgres.tf` | `enable_postgresql` |
| F43 | Gateway-controller pair is optional | config | `FyberLabs/infra:terraform/panopticon/gateway-controller.tf` | `default = null` |
| F44 | One shared deploy concurrency group | config | `FyberLabs/infra:.github/workflows/container-updates.yml` | `group: deploy` |
| F45 | Self-hosted runner labels | config | `FyberLabs/infra:.github/workflows/container-updates.yml` | `debrunner` |
| F46 | Host agent timers and jobs | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `lease_stop` |
| F47 | Host and CLI deny caller keys with these prefixes | code | `hyperme-sh/hypermesh-host:cmd/hypermesh-agent/supervisor.go` | `"hm_dev_", "hm_rtr_", "hm_site_"` |
| F48 | Device secret hm_dev_ | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `hm_dev_` |
| F49 | Site token hm_site_ | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `hm_site_` |
| F50 | Router pull uses hm_gw_ | README | `hyperme-sh/hypermesh-gateway:README.md` | `hm_gw_` |
| F51 | Older docs name the router credential hm_rtr_ | README | `hyperme-sh/hypermesh-docs:scale-wiring.md` | `` Router identity `hm_rtr_` `` |
| F52 | Shared secrets named in the edge config | README | `hyperme-sh/controlplane-edge:README.md` | `API_KEY_EXCHANGE_JWT_SECRET` |
| F53 | Owner Compose carries a separate secret per link | config | `FyberLabs/infra:terraform/panopticon-test/owner-compose/compose.yaml` | `plane_event_token` |
| F54 | Pricing release opens a PR against the panopticon compose | README | `hyperme-sh/hypermesh-pricing:README.md` | `panopticon compose` |
| F55 | Tenant variable for row-level security is transaction-local | code | `hyperme-sh/controlplane-tenancy:src/controlplane_tenancy/tenant_guc.py` | `set_config('app.current_tenant_id', :tid, true)` |
| F56 | Plane calls pricing on a timer | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `rounds/realtime` |
| F57 | Legacy orchestrator README claimed host-market pricing (superseded 2026-12-17) | README | `hyperme-sh/hypermesh-orchestrator:README.md` | v1: [orchestrator-v1-agent-routing.md](orchestrator-v1-agent-routing.md) — capacity placement only |
| F58 | acl-service holds Casbin policy and SociACL state | README | `hyperme-sh/acl-service:README.md` | `per-tenant [Casbin]` |
| F59 | Gateway package holds policy, ledger, closure and training modules | code | `hyperme-sh/hypermesh-gateway:src/hypermesh_gateway_service/` | `"path":"src/hypermesh_gateway_service/safety.py"` |
| F60 | controlplane-core re-exports historical api.* modules | README | `hyperme-sh/controlplane-identity:README.md` | `re-exports these` |
| F60b | controlplane-tenancy sets tenant DB variable and writes membership rows | README | `hyperme-sh/controlplane-tenancy:README.md` | `writes and reads membership rows` |
| F61 | controlplane-db keeps a frozen mixed migration chain | README | `hyperme-sh/controlplane-db:README.md` | `` The frozen mixed Alembic chain through `0053_onboarding_runs` `` |
| F62 | Registry reserves accounting events and lists group names | code | `hyperme-sh/controlplane-events:src/controlplane_events/schemas/registry.json` | `"payment.hypermesh.lease.outcome": "payment-service-lease-outcomes"` |
| F63 | Spine doc is a stub | README | `hyperme-sh/hypermesh-docs:multi-plane-spine.md` | `Status: stub. Cite only.` |
| F64 | Production release reconcile runs every 15 minutes | config | `FyberLabs/infra:.github/workflows/release-reconcile.yml` | `cron: '7,22,37,52 * * * *'` |
| F65 | Daily stable-tag job is not built yet, and several sites deploy production on merge | issue | `FyberLabs/infra#886` | `A scheduled daily job in this repository cuts the next stable patch tag` |
| F66 | Edge routes storage objects to a storage-only process | README | `hyperme-sh/controlplane-edge:README.md` | `CPEDGE_STORAGE_SERVICE_URL` |
| F67 | Edge access events are best effort | README | `hyperme-sh/controlplane-edge:README.md` | `best effort` |
| F68 | Staged promotion: canary beside the live colour, then automatic cutover | README | `hyperme-sh/hypermesh-docs:deployment/staged-prod-promotion.md` | `The tagged release starts on a new color beside the live color.` |
| F69 | Host agent requires Ubuntu | README | `hyperme-sh/hypermesh-host:README.md` | `Ubuntu` |
| F70 | Gateway posts usage counters back | README | `hyperme-sh/hypermesh-gateway:README.md` | `Usage counters` |
| F71 | Offline host fails the lease | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `host_offline` |
| F72 | Plane README covers devices, leases, tickets, grants, payouts and releases | README | `hyperme-sh/hypermesh-plane:products/hypermesh/README.md` | `hm_site_` |
| F73 | Failure refund rule: more than 30% used refunds the unused share, 30% or less refunds in full | README | `hyperme-sh/hypermesh-docs:public-bundle/payments.md` | `More than 30% used: the renter is refunded the unused share.` |
| F74 | Payments page still describes a stablecoin renter method (drift under the USD-only v0 decision) | README | `hyperme-sh/hypermesh-docs:public-bundle/payments.md` | `Renters pay for a lease in USDC on Base through Stripe.` |
| F75 | Shared Key Vault and foundation | config | `FyberLabs/infra:terraform/foundation/README.md` | `kv-fyber` |
| F76 | Config synced to GitHub secrets and Key Vault | README | `FyberLabs/infra:README.md` | `sync-keyvault-secrets` |
| F77 | Production roadmap gap 3 selects a production image by immutable digest | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `select an already-qualified image by immutable digest` |
| F78 | Host generates its WireGuard key locally | README | `hyperme-sh/hypermesh-host:README.md` | `WireGuard key` |
| F79 | Verification owns its tables | README | `quoted in hypermesh-docs/open-services.md` | `owns its PostgreSQL` |
| F80 | TEST deploy logic is in large scripts, two compose generations | config | `FyberLabs/infra:terraform/panopticon-test/files/` | `"path":"terraform/panopticon-test/files/refresh-test.sh"` |
| F81 | DB dump and restore-check timers exist on the TEST VM | config | `FyberLabs/infra:terraform/panopticon-test/files/` | `panopticon-pg-backup.timer` |
| F82 | auth-service stores SIWE challenges in Redis and binds the address (observed 2026-11-12; no longer a named exception, moving to Postgres per [auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59)) | README | `hyperme-sh/auth-service:README.md` | `SIWE challenges live in Redis` |
| F83 | TEST refresh writes the Kafka bootstrap env var | config | `FyberLabs/infra:terraform/panopticon-test/files/refresh-test.sh` | `compose_env KAFKA_BOOTSTRAP_SERVERS "kafka:19092"` |
| F84 | TEST startup creates a Kafka data directory | config | `FyberLabs/infra:terraform/panopticon-test/startup.sh.tpl` | `"$DATA_DIR/kafka"` |
| F85 | TEST sizing text names Redis and Kafka in the stack (both are to be removed) | config | `FyberLabs/infra:terraform/panopticon-test/variables.tf` | `Postgres + Redis + Kafka +` |
| F86 | TEST reconcile treats Kafka as a stateful service | code | `FyberLabs/infra:terraform/panopticon-test/files/plane-reconcile.py` | `acme\|certbot\|minio\|rabbit\|nats\|kafka\|zookeeper` |
| F87 | payment-service still has a Service Bus publisher path | code | `hyperme-sh/payment-service:src/payment_service/deposit_outbox.py` | `ServiceBusTenantEventPublisher` |
| F88 | Cleanup roadmap: no Kafka in Compose, events are the Postgres outbox | README | `hyperme-sh/hypermesh-docs:compose-early-test-cleanup-roadmap-2026-11-05.md` | `No Kafka service in the Compose file. Domain events are the Postgres outbox.` |
| F89 | Outbox tables live in the owning service schema and the relay claims rows there | README | `hyperme-sh/hypermesh-docs:compose-early-test-cleanup-roadmap-2026-11-05.md` | `The outbox tables live in the owning service's schema.` |
| F90 | Infra README: Service Bus is a future option | README | `FyberLabs/infra:terraform/panopticon/README.md` | `Service Bus is a future option, not part of the initial production design.` |
| F91 | Deployment doc: PostgreSQL is the event log and the self-hosted default | README | `hyperme-sh/hypermesh-docs:public-bundle/deployment-scenarios.md` | `The self-hosted default is PostgreSQL.` |
| F92 | Deployment doc: acl-service has an optional Service Bus package path | README | `hyperme-sh/hypermesh-docs:public-bundle/deployment-scenarios.md` | `acl-service needs the` |
| F93 | Prod target: one logical database per service on Flexible Server | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `One logical database per service` |
| F94 | Prod launch database is private and non-HA | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `Start with a private, non-HA production Flexible Server.` |
| F95 | Per-service pool limits must fit the server connection budget | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `Connection pools have explicit per-service limits` |
| F96 | Prod RPO 4 hours and RTO 2 hours | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `recovery point objective (RPO) is **4 hours**` |
| F97 | Canonical HAProxy terminates TLS on :443 | config | `FyberLabs/infra:terraform/panopticon-test/files/canonical-haproxy.cfg` | `bind :443 ssl crt /etc/haproxy/certs/ alpn h2,http/1.1` |
| F98 | Canonical HAProxy appends X-Forwarded-For and sets proto and port, no header strip | config | `FyberLabs/infra:terraform/panopticon-test/files/canonical-haproxy.cfg` | `http-request set-header X-Forwarded-Proto https` |
| F99 | Canonical HAProxy backends are plain HTTP on loopback | config | `FyberLabs/infra:terraform/panopticon-test/files/canonical-haproxy.cfg` | `server cpedge 127.0.0.1:18000 check` |
| F100 | No public Compose or Helm chart yet, generated manifest has no ingress | README | `hyperme-sh/hypermesh-docs:public-bundle/deployment-scenarios.md` | `It creates no ingress,` |
| F101 | coturn terminates its own TLS from ACME (named exception) | README | `FyberLabs/infra:terraform/panopticon-test/README.md` | `TLS from ACME` |
| F102 | Monitoring list includes database saturation and oldest pending event | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `oldest pending event` |
| F103 | Cloudflare proxy terminates TLS for s3r.ch prod | config | `FyberLabs/infra:terraform/s3rch/main.tf` | `TLS at Cloudflare` |
| F104 | Owner Compose services call each other over https with a private CA | config | `FyberLabs/infra:terraform/panopticon-test/owner-compose/compose.yaml` | `USER_SERVICE_URL: https://user:8000` |
| F105 | s3r.ch TURN VM: SSH only from allowed CIDRs, other ports from the internet | config | `FyberLabs/infra:terraform/s3rch/turn_server.tf` | `TCP 22 var.turn_ssh_allowed_cidrs only` |
| F106 | turn allocate mints time-limited relay credentials | README | `hyperme-sh/turn:README.md` | `TURN allocate mints time-limited relay credentials for client applications.` |
| F107 | s3r.ch TURN host is outside the converge workflows | config | `FyberLabs/infra:terraform/s3rch/turn_server.tf` | `The host is not in the vms group, so update_apps.yml,` |
| F108 | TEST NSG: no public UDP 5349 | README | `FyberLabs/infra:terraform/panopticon-test/README.md` | `No public UDP 5349.` |
| F109 | coturn runs in REST/HMAC mode | README | `FyberLabs/infra:terraform/panopticon-test/README.md` | `turnserver REST/HMAC` |
| F110 | TURN shared secret is read on the VM through its managed identity, scoped to one secret | config | `FyberLabs/infra:terraform/s3rch/turn_server.tf` | `read on the VM at service start through the VM managed identity` |
| F111 | Infra README: production bus is Service Bus, test stays Kafka | README | `FyberLabs/infra:README.md` | `` Prod Standard bus; topic `controlplane.events.v1`; test stays Kafka `` |
| F112 | Infra platform doc: Service Bus in the prod layer, leftover Kafka on the TEST VM | README | `FyberLabs/infra:docs/PLATFORM.md` | `` `vm-pano-test` keeps leftover Kafka. `` |
| F113 | Infra production inventory: Service Bus kept as optional transport | README | `FyberLabs/infra:docs/PRODUCTION-ROADMAP-INVENTORY.md` | `Future optional transport behind EventPublisher; not the default production bus` |
| F114 | Infra service ports doc: production Service Bus ports | README | `FyberLabs/infra:docs/SERVICE-PORTS.md` | `production Service Bus uses TCP 443/5671` |
| F115 | Infra public network doc: Service Bus Standard topic | README | `FyberLabs/infra:docs/azure-hypermesh-public-network.md` | `` Service Bus Standard `controlplane.events.v1` `` |
| F116 | Infra production config names the Service Bus connection-string secret | config | `FyberLabs/infra:config/environments/production.yaml` | `panopticon-prod-azure-service-bus-connection-string` |
| F117 | Infra Azure inventory lists the Service Bus namespace | config | `FyberLabs/infra:config/azure-inventory.yaml` | `Microsoft.ServiceBus/namespaces` |
| F118 | Infra verify script checks for Kafka bootstrap and the Service Bus Terraform file | code | `FyberLabs/infra:scripts/verify-infrastructure.py` | `compose_env KAFKA_BOOTSTRAP_SERVERS \"kafka:19092\"` |
| F119 | Legacy VM Compose file still carries Service Bus settings | config | `FyberLabs/infra:terraform/panopticon-test/owner-compose/operator-smoke/legacy-deployment/docker-compose.vm.yaml` | `AZURE_SERVICE_BUS_CONNECTION_STRING` |
| F120 | Plane product depends on the Service Bus package | config | `hyperme-sh/hypermesh-plane:products/hypermesh/pyproject.toml` | `"azure-servicebus>=7.12.0",` |
| F121 | Plane release transport check uses the Service Bus sender | code | `hyperme-sh/hypermesh-plane:products/hypermesh/scripts/check-release-transport.py` | `AzureServiceBusSender` |
| F122 | A historical plane test copy under infra builds a Service Bus payment consumer. The plane source location was not read | code | `FyberLabs/infra:terraform/panopticon-test/owner-compose/historical/plane-tests/test_guard_background_work.py` | `build_service_bus_payment_consumer` |
| F123 | payment-service access events use the Service Bus publisher type | code | `hyperme-sh/payment-service:src/payment_service/access_events.py` | `ServiceBusTenantEventPublisher` |
| F124 | payment-service accounting API reads the Service Bus connection string | code | `hyperme-sh/payment-service:src/payment_service/accounting_api.py` | `AZURE_SERVICE_BUS_CONNECTION_STRING` |
| F125 | Scale wiring doc: domain events stay on Service Bus | README | `hyperme-sh/hypermesh-docs:scale-wiring.md` | `Domain events stay Azure Service Bus` |
| F126 | Control plane doc: production bus is Service Bus | README | `hyperme-sh/hypermesh-docs:panopticon-control-plane.md` | `Production bus is Service Bus` |
| F127 | Analytics doc: phase 1 bus is Service Bus | README | `hyperme-sh/hypermesh-docs:analytics.md` | `Phase 1 bus is Azure Service Bus` |
| F128 | Public control-plane doc: hosted plane bus is Service Bus Standard | README | `hyperme-sh/hypermesh-docs:public-bundle/control-plane.md` | `is Azure Service Bus Standard` |
| F129 | Jobs and loaders doc lists Kafka for event types | README | `hyperme-sh/hypermesh-docs:jobs-and-loaders.md` | `` Eight `event_type`s on `controlplane.events.v1`. `` |
| F130 | Router door doc names Service Bus with the product event bus | README | `hyperme-sh/hypermesh-docs:router-door.md` | `` Azure Monitor / Service Bus / existing `hypermesh.*` events `` |
| F131 | Product design doc says core already has Kafka for events | README | `hyperme-sh/hypermesh-docs:product-design.md` | `` Kafka `controlplane.events.v1` `` |
| F132 | Owner rule: do not pin running services to versions, SHAs or digests | README | `hyperme-sh/hypermesh-docs:AGENTS.md` | `Do not pin running services to versions, commit SHAs or image digests` |
| F133 | Startup fixture scripts have a unit-test workflow | config | `FyberLabs/infra:.github/workflows/startup-identity-contracts.yml` | `python3 -m unittest discover -s scripts/startup-identity` |
| F134 | Nightly integration batch: one daily run, one concurrency group, cancels a superseded run | config | `FyberLabs/infra:.github/workflows/nightly-integration.yml` | `cron: '23 6 * * *'` |
| F135 | Nightly harness has its own unit and lint workflow | config | `FyberLabs/infra:.github/workflows/nightly-framework-tests.yml` | `python3 -m unittest discover -s scripts/nightly` |
| F136 | Definition of done: the nightly batch is not a closing condition | README | `hyperme-sh/hypermesh-docs:definition-of-done.md` | `The nightly batch is not a closing condition.` |
| F137 | One shared scheduler microservice is planned for conductor and visor | README | `hyperme-sh/hypermesh-docs:scheduler-future-leases-roadmap-2026-11-10.md` | `One scheduler microservice on hyperme.sh is shared by conductor and visor.` |
| F138 | Neutral accounting design: opaque references and integer quantities | README | `hyperme-sh/hypermesh-docs:design/accounting-isolation.md` | `Open services exchange opaque accounting references and integer quantities.` |
| F139 | Spanopticon is templates for independently owned service planes | README | `hyperme-sh/spanopticon:README.md` | `Documentation and deployment templates for independently owned service planes.` |
| F140 | Spanopticon README still describes a digest-supplied image | README | `hyperme-sh/spanopticon:README.md` | `an image you supply by immutable SHA-256 digest` |
| F141 | Startup fixtures: infra owns configuration and fixture reset, not user records | issue | `FyberLabs/infra#882` | `Own only deployment configuration and fixture setup/readiness/reset, not application user records.` |
| F142 | Dispatch index for the v0 owner slices and the nightly registration | issue | `FyberLabs/infra#921` | `Dispatch index for **42 owner slices**` |
| F143 | Production roadmap gap 6: Ubuntu is outside the set for new images | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `Ubuntu is outside that set for new images added under this build.` |
| F144 | Versioned roadmap: the generator still rejected tags at the audit | README | `hyperme-sh/hypermesh-docs:versioned-roadmap.md` | `still rejecting tags` |
| F145 | Spanopticon generator change accepts explicit tags in the configured registry | issue | `hyperme-sh/spanopticon#74` | `The active generator accepts explicit tags only in the configured registry/repository` |
| F146 | Production roadmap gap 4: renter HTTPS terminates on Azure | README | `hyperme-sh/hypermesh-docs:prod-infra-buildout-roadmap-2026-11-05.md` | `Renter HTTPS terminates on Azure.` |
| F147 | payment-service creates payout obligations and allocations from a delivered plane lease-outcome event, in one transaction | code | `hyperme-sh/payment-service:src/payment_service/obligations.py` | `Payment-owned obligation accounting from authenticated plane outcome facts.` |
| F148 | HTTP inbox that applies the relayed plane lease outcome, answering after commit | code | `hyperme-sh/payment-service:src/payment_service/outcome_api.py` | `@router.post("/payments/internal/lease-outcomes"` |
| F149 | Deposit success is committed in the transaction and the event goes to the owner-local outbox | code | `hyperme-sh/payment-service:src/payment_service/deposit_outbox.py` | `Deposit success is always transactional; optional Service Bus delivery follows.` |
| F150 | Self-custody USDC switch is retired and its message points at Stripe stablecoin payments | code | `hyperme-sh/payment-service:src/payment_service/usdc_config.py` | `Self-custody USDC rail is retired; use Stripe stablecoin payments` |
| F151 | Sandbox wallet top-up (onramp) module still present | code | `hyperme-sh/payment-service:src/payment_service/onramp.py` | `Sandbox wallet top-ups, independent of lease-payment settlement.` |
| F152 | Obligation rows carry a USDC atoms amount next to cents | code | `hyperme-sh/payment-service:src/payment_service/obligations.py` | `net_usdc_atoms bigint NOT NULL` |
| F153 | s3r.ch Terraform routes peer paths and static pages to Cloudflare Workers | config | `FyberLabs/infra:terraform/s3rch/prod_peer_edge.tf` | `resource "cloudflare_workers_route" "prod_peer"` |

## 11. Repository coverage and gaps

### 11.1 Coverage by repository

Depth key: **A** README, file tree and at least one code or config file read. **B** README and tree read. **C** README only, or read through another repo's quotes. **D** listed with its description only, not opened.

| Repository | Depth | Role in this file |
|---|---|---|
| hyperme-sh/hypermesh-plane | A | `hypermesh-service`, sections 2 to 8 |
| hyperme-sh/hypermesh-gateway | A | data-plane gateway |
| hyperme-sh/controlplane-edge | B | edge |
| hyperme-sh/controlplane-events | A | events, registry JSON read |
| hyperme-sh/payment-service | A | `app.py`, `access_events.py` and `accounting_api.py` read. The owner Compose file is in `FyberLabs/infra`, not here |
| hyperme-sh/hypermesh-host | A | `supervisor.go` read |
| hyperme-sh/hypermesh-ticket | C | ticket library |
| hyperme-sh/controlplane-identity | B | credential families |
| hyperme-sh/controlplane-tenancy | B | `tenant_guc.py` read |
| hyperme-sh/controlplane-db | C | migration chain |
| hyperme-sh/auth-service, user-service, api-keys-service, acl-service | B | identity and access |
| hyperme-sh/aiuditor | B | policy and contracts |
| hyperme-sh/ai-service, marketplace-service | B | consumers, not found in deploy config |
| hyperme-sh/oracles, turn | B | s3r.ch catalog |
| hyperme-sh/hypermesh-pricing, hypermesh-orchestrator, hypermesh-conductor | B | pricing and routing |
| hyperme-sh/controlplane-portal | B | portal and deploy README |
| hyperme-sh/hypermesh-cli | B | client |
| hyperme-sh/hypermesh-docs | A | AGENTS.md, the voice check script, spine stub, roadmaps, payments, scheduler, accounting, staged promotion and definition-of-done pages read |
| hyperme-sh/spanopticon | B | README, `docs/architecture.md`, `docs/runtime-contract.md` and the minimum profile read. Generator and service source not read |
| hyperme-sh/hypermesh | B | tree and README read, not mapped to a runtime service in this pass |
| hyperme-sh/verification | C | read through quotes in other docs |
| hyperme-sh/hypermesh-contract-authority | C | docs only |
| hyperme-sh/payments-access, hypermesh-visor, hypermesh-vscode, hypermesh-bench, market-sim, product-template, ssdmodeloptimization, aimonitoring-doc, .github | D | listed only |
| hyperme-sh/controlplane-api, -billing, -core, -keycloak, -models, -proto, -sdk, -tests | D | listed only, behavior inferred from other READMEs where cited |
| FyberLabs/infra | A | Terraform layers panopticon, panopticon-test, s3rch, hyperme, foundation read. Five workflows read (`container-updates`, `release-reconcile`, `nightly-integration` first lines, `nightly-framework-tests`, `startup-identity-contracts`). Others listed |
| FyberLabs/s3r.ch | B | tree and README read. Findings are in [#275](https://github.com/FyberLabs/s3r.ch/issues/275) to [#281](https://github.com/FyberLabs/s3r.ch/issues/281) |
| FyberLabs/SociACL | D | listed only. Findings are in [SociACL #156](https://github.com/FyberLabs/SociACL/issues/156) |
| FyberLabs/panopticon | D | archived, existence only. Not drawn. Dependencies on it are flagged in H4 |
| FyberLabs/hypermesh, FyberLabs/hypermesh-cli | none | not found in the FyberLabs listing. The hyperme-sh repositories of the same name are the live ones |

### 11.2 Gaps

1. **A clone-based pass is still needed.** All reading went through the GitHub API, as instructed (no clone was made). Code search over source folders returned no results, so source-level claims come from directory listings and files read by path, not from repo-wide search. Absence claims ("not found") mean not found in the files read or the search index.
2. **About twenty repositories were only listed** (`controlplane-*` libraries and several product repos; see the D rows above). Their behavior is inferred from other READMEs and is marked.
3. **TEST stack contents.** The 21-container list, the canonical generation files, the HAProxy rules beyond the README and the owner Compose fixture's full service list are not fully read. Container map shows named services only.
4. **Which event path is live on TEST.** TEST still carries Kafka config (F83 to F86). Whether the plane there publishes to the shared table, to Kafka or to both was not checked. Removal order depends on it. Under Option B the plane should use its owner outbox on TEST. Whether it does is unconfirmed.
5. **Idempotency.** Stripe webhook handling and the plane-to-payment settle call were not checked for idempotency keys.
6. **Edge rate limiting.** The edge README states a default of 600 requests per minute and an anonymous limit (F26). The code was not read, so whether the limit is shared across replicas is unknown.
7. **marketplace-service, ai-service, verification, oracles, turn, payments-access, contract-authority:** no deployment found in the infra layers read. They may run only in the owner Compose fixture or in a place not read.
8. **Workflows.** Five workflows were opened (section 11.1). The rest are listed by name.
9. **s3r.ch tenant.** The claim that s3r.ch runs in its own spanopticon tenant is not confirmed in the files read (D12).
10. **Spine B, D, E.** Marked Proposed because code was not found, not because it is known absent. Code-search coverage is limited (gap 1).
11. **Edge config coverage.** Only `canonical-haproxy.cfg` was read. Legacy `haproxy.cfg` (8 KB) was not, so rate limits or header rules there are unknown. No Helm chart was found to read (F100). Whether services honor `X-Forwarded-*` was not found in files read.
12. **Postgres facts not checked.** The offsite target of the TEST dump timers and the actual server settings on the TEST VM. The tenant variable is transaction-local (F55). Whether every handler keeps its queries in the transaction that sets it (a commit in the middle of a request clears it) was not checked.
13. **Exception coverage.** Other Redis references found in a repository search on 2026-11-14, not deployment-checked: the legacy deployment Compose files (Redis and Celery services, and a payout Redis variable), Celery and cache settings in `controlplane-api`, a Redis HTTP cache middleware in `controlplane-core`, Redis fixtures in `controlplane-tests`, and the Redis scrape job in the metrics collector (the sizing text also names Redis, F85). They belong to the legacy migration queue and none is declared in production Terraform. The coturn start script and its quota, CLI and admin settings were not read, so rate limits and management ports are unconfirmed.
14. **Money-from-event paths.** Only `obligations.py`, `outcome_api.py`, `obligation_handoff.py` and `deposit_outbox.py` were read in payment-service. The plane handler that moves a lease from `paid` to `starting` was not read (H9 rests on the README, F11). Other payment-service modules that read events were not inventoried. The stablecoin-related modules other than `onramp.py` and `usdc_config.py` (for example `stablecoin_checkout`, `charge_limits`) were not read. s3r.ch runs four Cloudflare Workers (pages and peer, prod and test) and they stay. The open item is the deploy-policy gap (M16).
15. **Excluded content.** Event namespaces and files from unrelated products appear in some sources and are deliberately not drawn.

## 12. Follow-ups (Proposed)

Dispatch index: [FyberLabs/infra#921](https://github.com/FyberLabs/infra/issues/921). Where an issue already exists it is linked and no new one is proposed. Items without a link are unfiled drafts.

1. Move the spine bodies out of the archived panopticon repo into `hypermesh-docs` and replace the stub (F63). Filed: [docs #508](https://github.com/hyperme-sh/hypermesh-docs/issues/508).
2. Remove Kafka and Service Bus (H5, section 5.2, F83 to F87, F111 to F131). Filed: [infra #934](https://github.com/FyberLabs/infra/issues/934), [payment-service #68](https://github.com/hyperme-sh/payment-service/issues/68), [plane #95](https://github.com/hyperme-sh/hypermesh-plane/issues/95), [docs #507](https://github.com/hyperme-sh/hypermesh-docs/issues/507).
3. Make the owner outbox the one event contract. Decision (2026-11-12): each service writes its outbox in the same transaction as the state change, an authenticated HTTP relay delivers the event, and the consumer's event_inbox dedupes by event id (section 5.4). The shared `controlplane_events` log is retired as a pattern, including as a lab default. Filed: [docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510). Rewrite the plane and events READMEs that still name the shared log (F14, F18, D28), then fix the registry: add `payout.due`, one `payment.succeeded` version, one payment consumer group name and one owner name for plane events (F62, D2, D9, D13). Filed: [controlplane-events #44](https://github.com/hyperme-sh/controlplane-events/issues/44). Outbox writes in the same transaction as the state change: [user-service #95](https://github.com/hyperme-sh/user-service/issues/95), [acl-service #74](https://github.com/hyperme-sh/acl-service/issues/74), [ai-service #29](https://github.com/hyperme-sh/ai-service/issues/29), [aiuditor #84](https://github.com/hyperme-sh/aiuditor/issues/84), [marketplace-service #27](https://github.com/hyperme-sh/marketplace-service/issues/27), [auth-service #53](https://github.com/hyperme-sh/auth-service/issues/53), [controlplane-core #53](https://github.com/hyperme-sh/controlplane-core/issues/53), [plane #101](https://github.com/hyperme-sh/hypermesh-plane/issues/101), [payment-service #72](https://github.com/hyperme-sh/payment-service/issues/72).
4. **Resolved 2026-11-14:** Redis is no longer a named exception. SIWE challenges move to the Auth service's Postgres ([auth-service#59](https://github.com/hyperme-sh/auth-service/issues/59)) and payout-address challenges to the Payment service's Postgres ([payment-service#97](https://github.com/hyperme-sh/payment-service/issues/97)). Redis is dropped from production and may return if a real need appears. Still open in this item: confirm the s3r.ch Gun and Blob scope (D20). Filed: [auth-service #52](https://github.com/hyperme-sh/auth-service/issues/52) (the Redis comparison, closed).
5. Treat Postgres as the concentration risk (H7): a durable TEST data disk, an offsite dump target and a registered restore check, then the production Flexible Server with one database per service (decision 2026-11-12). Filed: [infra #935](https://github.com/FyberLabs/infra/issues/935).
6. Keep the four scale seams clean without building them (section 5.3): outbox consumer interface, partitioning columns, read-only routes for replicas, per-service pool limits. No issue. This is a design rule.
7. coturn hardening (M14, named exception): host firewall behind the NSG, quota and bandwidth limits, no public admin port, certbot port 80 only in renewal windows, the s3r.ch TURN host in the patching lane, and a credential lifetime and rotation step. Filed: [infra #936](https://github.com/FyberLabs/infra/issues/936). It does not reopen the closed NSG inventory issue (#215).
7a. One TLS edge per profile (section 3.1): HAProxy in the Compose bundle and the planned Helm chart (F100), remove per-service TLS in owner Compose (F36), move portal.test behind HAProxy (F39), delete the legacy HAProxy config (F80). Filed: [infra #938](https://github.com/FyberLabs/infra/issues/938).
8. HAProxy forwarded headers: replace client-supplied `X-Forwarded-For`, `X-Forwarded-Host` and `X-Real-IP` from the connection, and add a trusted-proxy rule in services (F98, M13). Do not strip `X-Tenant-ID`: callers such as s3r.ch send it on purpose and the edge matches it to the credential's tenant (F01). Filed: [infra #937](https://github.com/FyberLabs/infra/issues/937).
9. Fyber prod origin lock: restrict the hyperme.sh app to Cloudflare once its DNS record is proxied (F38). Filed: [infra #939](https://github.com/FyberLabs/infra/issues/939). Still unfiled: verify the s3r.ch header condition (F37; [infra #741](https://github.com/FyberLabs/infra/issues/741) is closed, so this is unfiled) and write the same lock for the Container Apps prod plane (section 6, Proposed). Decide the Cloudflare question for the gateway chat hostname (F146).
10. Ticket and key custody: choose an asymmetric ticket signature such as Ed25519, so the gateway holds a verify-only public key. A verify-only key is not possible with a shared symmetric key. Decided: Ed25519 only, with no overlap period (decision 16). Move the signing key and the gateway WireGuard key out of env and the plane database into Key Vault references (H1). Filed: [plane #96](https://github.com/hyperme-sh/hypermesh-plane/issues/96).
11. Move verbs, safety, ledger, closure, history and training code out of the gateway process (H2, section 8.1). Unfiled.
12. Run the payment-service background loops in a separate worker process and add contract tests for Stripe webhook dedupe and the plane settle call (H6). Filed: [payment-service #69](https://github.com/hyperme-sh/payment-service/issues/69), [payment-service #70](https://github.com/hyperme-sh/payment-service/issues/70).
13. Repoint the TEST Compose source from the archived panopticon repo to the owner-repo channel path (H4). Deploys follow version or minor channel tags, never digests or commit pins. Filed: [infra #940](https://github.com/FyberLabs/infra/issues/940).
14. Write down one authorization decision point and one tenant-resolution rule, then retire the others (section 7). Unfiled.
15. Add a request rate limit at HAProxy (M3). The edge already limits requests (F26), so only HAProxy lacks one. Filed with item 8: [infra #937](https://github.com/FyberLabs/infra/issues/937).
16. Resolve the s3r.ch tenant question for oracles and payments-access (D12). Unfiled.
17. Take rates come from one config source, including payment-service's hard-coded 1200 and 1800 basis points (M7, D1). Tracked on [payment-service #71](https://github.com/hyperme-sh/payment-service/issues/71) and [plane #97](https://github.com/hyperme-sh/hypermesh-plane/issues/97). Update the edge-profile and router-credential wording in the roadmap and design pages (D3, D5). Filed: [docs #509](https://github.com/hyperme-sh/hypermesh-docs/issues/509).
18. Resolved 2026-11-27: production roadmap gap 3 now says a digest only verifies what a version tag resolved to, and container deploys are separate from Terraform (deploy model in the [2026-11-27 decisions](../decisions/2026-11-27-v0-design-locks.md)). Update the Spanopticon README (D24). Unfiled.
19. Resolved 2026-11-27: the SIWE payout-wallet binding is cut ([decision 3](../decisions/2026-11-27-v0-design-locks.md#3-no-siwe-payout-wallet-binding)). SIWE login stays for s3r.ch, with its challenge store in the Auth Postgres.
20. Event delivery shape: decided as Option B on 2026-11-12 (section 5.4). Remaining work is in item 3. No separate issue.
21. Fix the deploy model gaps behind the daily-tag design: build the daily tagger and move hyperme.sh, brewnix.com, repos.fyberlabs.com and one managed customer site off merge-to-production (D26). Filed: [infra #886](https://github.com/FyberLabs/infra/issues/886), with [infra #846](https://github.com/FyberLabs/infra/issues/846) for the s3r.ch canary.
22. Move payout-obligation creation and lease confirmation off event delivery (H8, H9, D29). Decision (2026-11-12): money state commits only in the owning service's ACID transaction. Events go per-service outbox, then an authenticated HTTP relay, then the consumer's event_inbox, deduped by event id. The shared `controlplane_events` log is retired as a pattern, including as a lab default ([docs #510](https://github.com/hyperme-sh/hypermesh-docs/pull/510)). Filed: payout obligation from the plane outcome event [payment-service #71](https://github.com/hyperme-sh/payment-service/issues/71); the plane deciding paid and start from the payment event payload [plane #100](https://github.com/hyperme-sh/hypermesh-plane/issues/100).
23. Stablecoin and onramp are post-v0 (M15, D30). [docs #511](https://github.com/hyperme-sh/hypermesh-docs/pull/511) marks USDC and stablecoin as post-v0 across the docs. Stablecoin checkout and the USDC config are off by default in code. The `payments/usdc/lease-payments` route name and `net_usdc_atoms` are a v0 go-live blocker on [payment-service #73](https://github.com/hyperme-sh/payment-service/issues/73), which makes `net_usdc_atoms` and `host_wallet` nullable for USD and Connect obligations. Companions: [plane #102](https://github.com/hyperme-sh/hypermesh-plane/issues/102) moves to `/payments/usd/lease-payments` with USD as the default currency, [billing #31](https://github.com/hyperme-sh/controlplane-billing/issues/31) adds the checkout URL and status, and [portal #113](https://github.com/hyperme-sh/controlplane-portal/issues/113) adds the Pay button and return URL.
24. Cover the four s3r.ch Cloudflare Workers (pages and peer, prod and test) in canary and rollback, and publish the prod static Worker by channel tag (M16). The Workers stay. Azure compute does not migrate to Workers. This is a deploy-policy gap, not drift. Filed: [infra #949](https://github.com/FyberLabs/infra/issues/949).

Linked prior findings: [infra #921](https://github.com/FyberLabs/infra/issues/921), [s3r.ch #275](https://github.com/FyberLabs/s3r.ch/issues/275) to [#281](https://github.com/FyberLabs/s3r.ch/issues/281), [SociACL #156](https://github.com/FyberLabs/SociACL/issues/156), [infra #741](https://github.com/FyberLabs/infra/issues/741), [infra #693](https://github.com/FyberLabs/infra/issues/693).

## 13. Planned work from the docs (Proposed)

This section draws work that the design pages and open issues describe and the code does not yet have. Everything here is Proposed unless a row says it exists. Sources are the design pages in `hypermesh-docs`, the dispatch index [infra #921](https://github.com/FyberLabs/infra/issues/921) and the linked owner issues. Nothing here is a requirement of this file.

### 13.1 Staged production promotion, daily tags and flags

Design: `deployment/staged-prod-promotion.md` (F68), merged through [docs #500](https://github.com/hyperme-sh/hypermesh-docs/pull/500) and [#506](https://github.com/hyperme-sh/hypermesh-docs/pull/506). Implementation lives in infra, s3r.ch and hypermesh. No part of phase 2 is built.

```mermaid
flowchart LR
  merge["merge to the default branch"] --> test["TEST on the moving test channel<br/>signed test manifest"]
  test --> tagger["daily stable-tag job<br/>infra 886, not built"]
  tagger --> rec["release-reconcile.yml<br/>every 15 min, highest stable tag"]
  rec --> static["static and marketing sites<br/>no canary, rollback is a new higher patch tag"]
  rec --> canary["production canary<br/>small traffic weight on the new colour"]
  canary --> cut["automatic blue/green cutover<br/>no approval gate"]
  canary -.->|"window fails"| keep["previous colour keeps serving"]
  subgraph FL["Phase 1 flags and A/B"]
    sdk["OpenFeature SDK in each app"] --> gb["GrowthBook, self-hosted, per tenant<br/>infra 845"]
  end
  classDef proposed stroke-dasharray: 5 5,stroke:#888,fill:#f7f7f7
  class tagger,canary,cut,keep,sdk,gb proposed
```

| Piece | What the design says | Owner issue |
|---|---|---|
| Daily static tags | A daily job cuts the next stable patch tag when TEST has a new commit beyond the last tag and CI is green. It skips otherwise. A dispatch cuts an urgent tag of a tested commit. It never re-tags a commit that already has a stable tag. Rollback is a new higher patch tag that points at the previous good artifact, so the 15-minute reconciler does not reselect the bad release | [infra #886](https://github.com/FyberLabs/infra/issues/886) |
| Canary then blue/green | A new colour starts beside the live one with a small traffic weight. If the window passes, cutover is automatic with no owner approval gate. A failed canary never cuts over | [infra #846](https://github.com/FyberLabs/infra/issues/846) |
| s3r.ch mechanism | App Service deployment slots after a plan upgrade from B1 to Standard, behind the existing Cloudflare hostname and origin header rules | infra #846 |
| Spanopticon prod mechanism | Container Apps revision traffic weights, one rollout for all hosted tenants | infra #846 |
| Flags and A/B | OpenFeature SDK with a self-hosted GrowthBook provider, sticky assignment that ignores which colour served the request, first-party pseudonymous events | [infra #845](https://github.com/FyberLabs/infra/issues/845), [s3r.ch #337](https://github.com/FyberLabs/s3r.ch/issues/337), [hypermesh #66](https://github.com/hyperme-sh/hypermesh/issues/66), [portal #98](https://github.com/hyperme-sh/controlplane-portal/issues/98) |

Fragility this exposes: the canary signal comes from Azure Monitor queries, not from events (F68). The reconciler and every future colour must keep the origin lock (section 6). Release selection by digest in the production roadmap conflicts with the channel rule (D23). Several static sites deploy production on every merge today (D26).

### 13.2 Production startup fixtures

Source: [infra #882](https://github.com/FyberLabs/infra/issues/882) (F141) and production roadmap gap 9. Infra owns the declared configuration and a repeatable fixture with setup, readiness and reset. Infra does not write application user records. The user, auth, ACL and Keycloak services own the records. The fixtures declare distinct organizations for fyberlabs, hyperme.sh and a managed customer tenant, bound to immutable Entra identifiers and never to a matching email. Nothing here is provisioned yet.

```mermaid
flowchart LR
  i882["infra 882<br/>declared config, fixture setup and reset"] --> u92["user-service 92<br/>person, organizations, memberships"]
  u92 --> a50["auth-service 50<br/>bind by immutable Entra scope"]
  a50 --> acl71["acl-service 71<br/>separate platform and organization grants"]
  acl71 --> kc31["controlplane-keycloak 31<br/>broker and administrator configuration"]
  kc31 --> sp72["spanopticon 72<br/>resumable startup reconciliation"]
  sp72 --> s363["s3r.ch 363<br/>keep the SEA identity through linked login"]
  classDef proposed stroke-dasharray: 5 5,stroke:#888,fill:#f7f7f7
  class i882,u92,a50,acl71,kc31,sp72,s363 proposed
```

Each arrow is a prerequisite in the dispatch index. `startup-identity-contracts.yml` runs unit tests for the fixture scripts (F133). The first-boot, concurrent-retry and partial-failure scenarios belong to the nightly batch (section 13.6).

### 13.3 Unified scheduler and future reservations

Source: `scheduler-future-leases-roadmap-2026-11-10.md` (F137) and the v1 rows of the versioned roadmap. Planned for v1, with sniping deferred to v2.

```mermaid
flowchart LR
  cond["hypermesh-conductor<br/>what runs"] --> sch
  vis["hypermesh-visor<br/>where and when locally"] --> sch
  orc["hypermesh-orchestrator<br/>rule sets, auto-commit rules"] --> sch
  sch["scheduler service<br/>one queue of jobs and lease reservations"]
  sch --> mk["marketplace-service<br/>entitlement backs each reservation"]
  sch --> pay["payment-service<br/>pay or authorize at booking, failure refunds"]
  mk --> pl["hypermesh-plane<br/>runs the lease at its start"]
  classDef proposed stroke-dasharray: 5 5,stroke:#888,fill:#f7f7f7
  class sch proposed
```

Key rules: one shared queue holds jobs and reservations. A reservation is at most one day of allocation booked up to one week ahead. A job that cannot start now waits for a slot and does not fail because the mesh is full. Auto-commit is an ordinary booking in the payer's name through payment-service, limited by price ceiling, per-booking and period caps and an organization approval threshold. Share and release stay inside one organization and move no money. The scheduler takes no payment, executes no lease and keeps no second lease ledger. This reduces the "lease state" duplication only if marketplace entitlements stay the single commercial record (section 7).

### 13.4 Neutral accounting

Source: `design/accounting-isolation.md` (F138), docs #483. Open services exchange opaque accounting references and integer quantities. The private hosted backend keeps payment-provider IDs, currency, fees, tax and payout state, and Stripe stays the hosted rail (section 4.3).

| Piece | Design |
|---|---|
| Operations | capabilities, quote, reserve, commit, release, record_usage, balance or entitlement, optional settle. Every mutation takes an idempotency key and a replay returns the original result |
| Backends | `internal` (default, Postgres quotas), `none` (single-user lab, still enforces authentication and tenant isolation), `http` (fails closed, never falls back to `none`). Selected by `ACCOUNTING_BACKEND` |
| Events | `accounting.reserved.v1`, `accounting.committed.v1`, `accounting.released.v1` exist as schema files in `controlplane-events`, and `usage.recorded.v1` is named in the design |
| Order | billing extraction ([billing #21](https://github.com/hyperme-sh/controlplane-billing/issues/21), then #25), event contracts ([events #42](https://github.com/hyperme-sh/controlplane-events/issues/42)), hosted adapter ([payment-service #62](https://github.com/hyperme-sh/payment-service/issues/62)), plane ([#87](https://github.com/hyperme-sh/hypermesh-plane/issues/87)), AI ([#22](https://github.com/hyperme-sh/ai-service/issues/22)), marketplace ([#20](https://github.com/hyperme-sh/marketplace-service/issues/20)), access ([#23](https://github.com/hyperme-sh/payments-access/issues/23)), portal ([#93](https://github.com/hyperme-sh/controlplane-portal/issues/93)) |

This is the intended single meter for the five metering writers in section 7. The proposed `controlplane-accounting` repository is not accessible, so the package is staged in billing. Hosted behavior stays on its existing path until the hosted adapter is compatible.

### 13.5 Service channels

TEST services follow a moving channel and take independent compatible patches. Exact versions and digests identify downloadable bundles and verification records, not running services (F132, F144).

| Slice | State in the dispatch index | Issue |
|---|---|---|
| Shared publisher accepts service channels | done | [.github #18](https://github.com/hyperme-sh/.github/issues/18) |
| Spanopticon generator and validators | closed, implemented in a change that was awaiting merge when the index comment was posted (F145) | [spanopticon #70](https://github.com/hyperme-sh/spanopticon/issues/70) |
| Consumers: host, plane, aiuditor, user-service, pricing, gateway, payment-service | open | [host #209](https://github.com/hyperme-sh/hypermesh-host/issues/209), [plane #93](https://github.com/hyperme-sh/hypermesh-plane/issues/93), [aiuditor #82](https://github.com/hyperme-sh/aiuditor/issues/82), [user-service #91](https://github.com/hyperme-sh/user-service/issues/91), [pricing #13](https://github.com/hyperme-sh/hypermesh-pricing/issues/13), [gateway #54](https://github.com/hyperme-sh/hypermesh-gateway/issues/54), [payment-service #64](https://github.com/hyperme-sh/payment-service/issues/64) |
| Nightly registration of the channel scenarios | open | [infra #922](https://github.com/FyberLabs/infra/issues/922) |

Drift that remains: the Spanopticon README still says digest (D24) and the production roadmap gap 3 says digest (D23).

### 13.6 Definition of done and the nightly batch

Rules from the docs repository (F132, F136): a pull request runs unit and contract tests and a CI smoke check scoped to the services it touches. The full integration suite runs once a night in CI against `main` (F134), in one concurrency group that cancels a superseded run. Nobody runs integration or end-to-end tests by hand on hosts or shared resources. A closed issue stays closed when the nightly run fails: CI files a new issue and links the closed one. Merges are never held for a live run.

Consequences for this file: fragility findings are checked by unit and contract tests in each owner repository, and a finding that needs a full-flow check is registered as a nightly scenario ([infra #922](https://github.com/FyberLabs/infra/issues/922) for accounting, channels and release adapters, [#923](https://github.com/FyberLabs/infra/issues/923) for startup identity and flag browser flows). The harness has its own unit and lint workflow (F135).

### 13.7 Spanopticon as the general SaaS framework and tenant model

Spanopticon is the documentation and deployment templates for independently owned service planes (F139). A plane combines services behind explicit identity, tenant, event and operations contracts. Service implementations and release cycles stay in their own repositories.

| Layer | Contract |
|---|---|
| Service | owns its API, schema and migrations. Others call its public API or consume versioned events and never read its private tables |
| Image | Linux, UID 65532, port 8080, `GET /healthz` and `GET /readyz`, read-only root filesystem, SIGTERM handled. No identity, tenancy, database or event credentials are baked in |
| Identity and tenant | validate token issuer, audience, expiry and tenant scope at every authority boundary. The identity claim is `https://spanopticon.dev/tenant_id` (F25). The minimum profile signs tokens for two tenants and the API returns 403 for the other tenant |
| Assurance | a plane must select `kyc`, `verification` or `both`, and an absent selection is rejected before any output is created |
| Output | the generator writes Docker Compose and Kubernetes manifests only. It deploys nothing. The generated manifest has no ingress (F100) |
| Hosted tenants | one Spanopticon production rollout serves s3r.ch, hyperme.sh and managed customer tenants (F68) |

Findings: the standard Compose and Helm bundle that Profile A needs (section 3.1) is this generator's output, so the HAProxy edge must be added there (follow-up 7a). Spanopticon source was not read, only its README, architecture page, runtime contract and minimum profile (section 11.1).
