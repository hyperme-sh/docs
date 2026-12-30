# Hypermesh database isolation, Plane dependencies, and production edge

Date: 2026-12-27

Public overview of Hypermesh database ownership, Plane dependencies, and the
production edge on Cloudflare and Azure. It is a sanitized companion to
[FyberLabs/infra#5429](https://github.com/FyberLabs/infra/pull/5429); resource
names, network ranges, vault identifiers, and findings tables stay in that
private review. This page follows the [v0+ design paper](v0-plus-design-paper.md)
and [production compute and edge snapshot](../architecture/production-compute-and-edge.md).

## Contents

- [1. Database and data-plane isolation](#1-database-and-data-plane-isolation)
- [2. Database isolation by service](#2-database-isolation-by-service)
- [3. Plane usage and dependencies](#3-plane-usage-and-dependencies)
- [4. Plane callers and callees](#4-plane-callers-and-callees)
- [5. Production edge topology](#5-production-edge-topology)
- [6. Target placement of API keys, tickets and Marketplace](#6-target-placement-of-api-keys-tickets-and-marketplace)

## 1. Database and data-plane isolation

Plane owns the Hypermesh database on a private PostgreSQL Flexible Server.
Owner services reach shared row data through Plane HTTP APIs and typed events;
per-service schemas and roles live in the Plane-owned database, not separate
logical databases per consumer. Spanopticon enterprise
[service-requirements](https://github.com/hyperme-sh/spanopticon) templates are
the authoritative source for which services receive a database connection in
production. Those templates give a connection only to Plane and AIuditor; API
keys forwards requests without opening a database.

Named exceptions outside the Plane-owned Postgres are Keycloak identity data,
AIuditor's own logical database, and VictoriaMetrics with VictoriaLogs (no
telemetry in Postgres). Archive (events) is not a separate logical database in
the current model; event facts commit in producer outboxes on the Plane
database and relay over HTTP.

```mermaid
flowchart TB
  subgraph CP["Control-plane services"]
    direction LR
    MIG["<b>Services on Plane APIs</b><br/>Auth, User, ACL, Payment, Storage<br/>Consolidated reads and writes via Plane<br/>User migration is opt-in"]
    PLANE["<b>Plane</b><br/>Leases, hosts and admission<br/>Owner schemas and outbox/inbox<br/>Database: plane"]
    OTHER["<b>Separate datastore owners</b><br/>Keycloak identity<br/>AIuditor logical DB<br/>API keys and Marketplace proxies (see section 6)"]
    STATELESS["<b>AI service and TURN</b><br/>HTTP persistence only<br/>No service-owned database"]
    MIG -- "HTTP API" --> PLANE
  end

  subgraph PG["PostgreSQL Flexible Server · private, VNet-integrated · TLS verify-full"]
    direction TB
    DBPLANE[("<b>Database: plane</b><br/>Per-service schemas and roles<br/>service_outbox, event_inbox<br/>Consolidated domain tables<br/>Managed identity authentication")]
    DBOTHER[("<b>Separate logical databases</b><br/>aiuditor<br/>Keycloak identity")]
  end

  subgraph EV["Event delivery"]
    direction LR
    EV1["<b>1. Producer transaction</b><br/>Domain change + service_outbox<br/>committed in one transaction"]
    EV2["<b>2. Authenticated HTTP relay</b><br/>Bearer token + Idempotency-Key<br/>Retries until receiver commits"]
    EV3["<b>3. Consumer inbox</b><br/>event_inbox removes duplicates<br/>on consumer schemas in plane DB"]
    EV1 -- "committed event" --> EV2 -- "HTTP delivery" --> EV3
  end

  subgraph DP["Data-plane traffic and other stores"]
    direction TB
    subgraph DPW["Workload path"]
      direction LR
      RENTER["<b>Renter client</b><br/>Workloads"]
      GW["<b>Gateway</b><br/>Checks signed tickets"]
      HOST["<b>Host workload</b><br/>Generates its own key"]
      RENTER -- "HTTPS" --> GW -- "WireGuard" --> HOST
    end
    subgraph DPT["TURN relay path"]
      direction LR
      BPEER["<b>Browser peer</b><br/>WebRTC media"]
      COTURN["<b>coturn</b><br/>STUN/TURN and TURNS"]
      RPEER["<b>Remote peer</b><br/>Relayed media"]
      BPEER -- "TURN" --> COTURN -- "Relay" --> RPEER
    end
    STORES["<b>Other stores</b><br/>Azure Blob Storage: Plane models and updates<br/>VictoriaMetrics and VictoriaLogs (exception)"]
    DPW ~~~ DPT
    HOST ~~~ STORES
  end

  subgraph CONV["Database conversion target"]
    direction LR
    LINK["<b>API keys, tickets, Marketplace</b><br/>See section 6"]
  end

  MIG -- "PgBouncer or direct" --> DBPLANE
  PLANE -- "PostgreSQL" --> DBPLANE
  OTHER -- "PgBouncer" --> DBOTHER
  DBPLANE ~~~ EV1
  EV3 ~~~ RENTER
  STORES ~~~ LINK

  classDef stateless stroke-dasharray:6 4;
  class STATELESS stateless;
```

Legend: solid arrows are requests or database connections; dashed boxes mark
services with no service-owned database.

The event path is a transactional outbox, an authenticated HTTP relay, and a
consumer inbox that removes duplicates by event id. Money and lease-confirmation
state commit only in the owning service's transaction; events are derivative
facts. WireGuard, TURN and inference traffic do not pass through the database.

API keys, lease tickets, and Marketplace listing storage have a single target
placement described in [section 6](#6-target-placement-of-api-keys-tickets-and-marketplace).

## 2. Database isolation by service

Per-service database access follows Spanopticon enterprise service-requirements
templates and infra rule R44: Plane owns the shared data plane; templates assign
a database connection to Plane and AIuditor only. API keys has no database
connection in those templates (it forwards to Plane).

| Service | Database access | Notes |
| --- | --- | --- |
| Plane | `plane` database | Owns Hypermesh schemas, outbox and inbox; separate runtime and migration roles; pooled owner access per design paper D9 |
| Auth | Plane APIs | Token issuance records and events; no separate `auth` database in the target model |
| User | Plane APIs (optional Plane-only runtime) | Organization and identity authority via Plane |
| ACL | Plane policy store over HTTP | Tenant policies and directory data |
| Payment | Plane budget API | Lease payment state in Plane-owned schemas |
| Storage (`controlplane-core`) | None of its own | Plane API; Azure Blob Storage for provider operations |
| AIuditor | `aiuditor` logical database | Separate logical database on the owners server (named exception) |
| Archive (events) | Plane-owned schemas | Producer outboxes and consumer inboxes on `plane`; not a separate `archive` logical database |
| Keycloak | `keycloak` logical database | Identity provider data (named exception) |
| API keys (`api-keys-service`) | None in service-requirements templates | Proxies Plane's organization key API without a database connection |
| Marketplace (`marketplace-service`) | Plane-backed listing APIs today | Listing-only mode proxies to Plane; see section 6 for consolidation target |
| AI service | None | Persistence through Plane HTTP APIs; no service-owned database or migration step (see [startup consumers](../architecture/startup-consumers.md)) |
| TURN (`turn`) | None | HTTP persistence and relay only; no service-owned database or migration step (see [startup consumers](../architecture/startup-consumers.md)) |
| Tickets (`hyperme-sh/ticket` library) | None | Stateless library; signing described in section 6 |
| Gateway | None | Verifies lease tickets locally with verify-only keys |
| VictoriaMetrics / VictoriaLogs | Own VM store | Named exception; telemetry not stored in Postgres |

## 3. Plane usage and dependencies

The Hypermesh **backend** is the control plane; **Plane** is the data plane for
leases, capacity, consolidated owner data, and the outbox/inbox event path.
User, Payment, AIuditor and ACL both call Plane and receive calls from it.

```mermaid
flowchart TB
  subgraph IN["Inbound callers"]
    direction TB
    C1["<b>controlplane-edge</b><br/>CLI, Portal and VS Code · authenticated proxy"]
    C2["<b>Host agent</b><br/>Device credential · /agent/ routes"]
    C3["<b>Gateway</b><br/>Service credential<br/>Verifies lease tickets locally"]
    C4["<b>Auth, User, ACL</b><br/>Scoped bearer tokens"]
    C5["<b>Payment</b><br/>Scoped bearer tokens · budgets and events"]
    C6["<b>AIuditor</b><br/>Operator JWT or service credential"]
    C7["<b>Storage, Marketplace, API keys</b><br/>Service credentials"]
    C8["<b>Conductor, Orchestrator</b><br/>Accounting token or renter API key"]
  end

  PLANE["<b>hypermesh-plane</b><br/>Repository: hyperme-sh/plane<br/><br/>Leases and capacity<br/>Host enrollment<br/>Tenant authorization checks<br/>Consolidated domain APIs<br/>Outbox and inbox<br/><br/>Database: plane"]

  subgraph OUT["Outbound callees"]
    direction TB
    D1["<b>User service</b><br/>Identity, organization and key authority"]
    D2["<b>Payment service</b><br/>Payment checks and lease-outcome events"]
    D3["<b>AIuditor</b><br/>Contracts, certification, model admission"]
    D4["<b>ACL service</b><br/>Squad delegation snapshots"]
    D5["<b>Pricing</b><br/>Stateless quotes"]
    D6["<b>Configured event receiver</b><br/>Device, job and lease-boundary events"]
    D7["<b>Azure Blob Storage</b><br/>Managed identity · models and updates<br/>Read-only user-delegation SAS for updates"]
  end

  C1 --> PLANE
  C2 --> PLANE
  C3 --> PLANE
  C4 <--> PLANE
  C5 <--> PLANE
  C6 <--> PLANE
  C7 --> PLANE
  C8 --> PLANE

  PLANE <--> D1
  PLANE <--> D2
  PLANE <--> D3
  PLANE <-.-> D4
  PLANE --> D5
  PLANE -. "events" .-> D6
  PLANE --> D7

  subgraph NODIRECT["Services without a direct outbound Plane call"]
    direction LR
    N1["<b>Pricing and Oracles</b><br/>Pricing only receives calls<br/>Oracles: no persistent state"]
    N2["<b>TURN and Keycloak</b><br/>TURN issues relay credentials<br/>Keycloak provides sign-in"]
    N3["<b>AI service</b><br/>Calls ACL and User<br/>Reads listings via Plane APIs (target)"]
    N4["<b>VS Code extension, Visor</b><br/>VS Code: Edge and Gateway<br/>Visor: mainly Conductor"]
  end
  D7 ~~~ N1
```

Legend: solid arrows are synchronous HTTP calls; two-headed arrows mark services
that both call Plane and receive calls from it (User, Payment, AIuditor, and ACL
optionally); the dashed arrow to the event receiver is asynchronous event
delivery. Marketplace, API keys, and ticket signing targets are in
[section 6](#6-target-placement-of-api-keys-tickets-and-marketplace).

## 4. Plane callers and callees

| Direction | Service | Protocol | Responsibility |
| --- | --- | --- | --- |
| Inbound | controlplane-edge | HTTP proxy to `/api/v1/hypermesh`; user JWT or API key | Public entry for CLI, Portal browser and VS Code extension. |
| Inbound | Host agent | HTTPS; device credential | Heartbeats, jobs, tunnel negotiation and results under `/api/v1/hypermesh/agent/`. |
| Inbound | Gateway | HTTP; service credential | Pulls tickets and tunnel state, checks lease control, posts metrics. Verifies lease tickets locally with verify-only keys; Plane holds signing material. |
| Inbound | Auth | HTTP; scoped bearer token | Writes token-issuance records and derivative events. |
| Inbound | User | HTTP; bearer token | Reads Plane data for User predicates; optional Plane-only runtime. |
| Inbound | ACL | HTTP; separate read, write and user-created bearer tokens | Stores and reads tenant policies and directory data. |
| Inbound | Payment | HTTP; separate scoped bearer tokens | Budget operations, outcome reads and payment outcome delivery. |
| Inbound | AIuditor | HTTP; operator JWT or service credential | Reads devices, leases and checkout principals; creates auditor tickets. |
| Inbound | Storage (`controlplane-core`) | HTTP; bearer token | Manages tenant storage providers. |
| Inbound | Marketplace | HTTP; service credential | Plane-backed listing API for create, list and get in listing-only mode. Target: section 6. |
| Inbound | API keys | HTTP; API key or service credential | Proxy for Plane's organization key API. Target: callers use Plane directly (section 6). Exchanging an API key for a short-lived session token stays at auth/edge with asymmetric signing (JWKS). |
| Inbound | Conductor | HTTP; accounting token | Registers lease reservations. |
| Inbound | Orchestrator | HTTP; renter API key | Reads host tickets and opens leases. No database. |
| Outbound | User service | HTTP; bearer token | Resolves host identity, organization, billing context and key authority. |
| Outbound | Payment service | HTTP; bearer token | Checks lease payment. A separate event relay sends committed lease outcomes. |
| Outbound | AIuditor | HTTP; service credential | Fulfills contracts, reads certification suites and requests private-model admission. |
| Outbound | ACL service | HTTP; service credential | Reads agent delegation snapshots. |
| Outbound | Pricing | HTTP; service credential | Calculates prices without storing state. |
| Outbound | Event receiver | HTTPS events; producer bearer tokens | Delivers committed device, job and lease-boundary facts to configured receivers. |
| Outbound | Azure Blob Storage | HTTPS; Plane managed identity | Stores private model uploads and issues read-only SAS links for host updates. |
| Indirect | Pricing, Oracles, TURN, Keycloak | No outbound Plane call | Pricing receives Plane calls. TURN serves relay credentials. Keycloak authenticates people. |
| Indirect | AI service | HTTP to ACL and User | Plane-backed usage and listings; no service-owned database. |
| Indirect | Tickets (`hyperme-sh/ticket` library) | Library call | Not a service. Signing and verification: section 6. |
| Indirect | VS Code extension and Visor | VS Code through Edge and Gateway; Visor mainly through Conductor | Indirect Plane users. |

## 5. Production edge topology

Cloudflare is the public TLS edge for `hyperme.sh`. Production Portal is served
from **Cloudflare Workers** on `portal.hyperme.sh` (static operator console and
API routes to owner services). Other proxied HTTPS hostnames connect to the
unified Hypermesh Edge scaling unit on Azure, where HAProxy terminates origin TLS
and routes requests to internal owner services on Azure Container Apps. Hosts and
renters also reach Gateway over WireGuard, directly on UDP 51820 or encapsulated
over WebSocket on TCP 443, and TURN clients reach coturn on the edge unit.

```mermaid
flowchart TB
  subgraph PUB["Public edge"]
    direction TB
    USERS["<b>Internet users</b><br/>Browsers, CLI, Portal"]
    CF["<b>Cloudflare · hyperme.sh</b><br/>Public TLS edge<br/>Proxied hostnames<br/>Full (Strict) origin TLS"]
    PORTALWK["<b>Portal Worker</b><br/>portal.hyperme.sh<br/>Operator console"]
    USERS --> CF
    CF --> PORTALWK
  end

  subgraph EXT["Direct paths outside Cloudflare HTTP proxy"]
    direction LR
    WGCLIENTS["<b>Hosts and renters</b><br/>WireGuard UDP 51820<br/>Via Azure load balancer"]
    WSSCLIENTS["<b>Hosts on restricted networks</b><br/>WireGuard over WebSocket<br/>HTTPS on TCP 443"]
    TURNCLIENTS["<b>TURN clients</b><br/>STUN/TURN 3478<br/>TURNS 5349"]
  end

  subgraph VNET["Azure production VNet · East US 2"]
    direction TB
    subgraph EDGE["Unified Edge scaling unit · VMSS and Standard Load Balancer"]
      direction TB
      LBNSG["<b>Load balancer and NSG</b><br/>TCP 443 from Cloudflare<br/>WireGuard UDP 51820<br/>Health probes"]
      HAPROXY["<b>HAProxy on edge VMSS</b><br/>Terminates origin TLS<br/>Routes to internal services<br/>WebSocket tunnel fallback"]
      GWVM["<b>Gateway on edge VMSS</b><br/>WireGuard termination<br/>Routes inference and workloads<br/>Calls Plane for lease state"]
      COTURN["<b>coturn on edge VMSS</b><br/>STUN/TURN and TURNS<br/>Media relay"]
      LBNSG -- "origin TLS" --> HAPROXY
      LBNSG -- "UDP 51820" --> GWVM
      HAPROXY -. "WebSocket tunnel" .-> GWVM
    end
    subgraph ACA["Internal Azure Container Apps"]
      direction LR
      CPEDGE["<b>controlplane-edge</b><br/>Authenticates and proxies API calls<br/>Forwards /api/v1/hypermesh to Plane"]
      KC["<b>Keycloak</b><br/>Sign-in and identity"]
      PLANE["<b>Plane</b><br/>Data plane APIs, leases, host agents"]
      OWNERS["<b>Other owner services</b><br/>Auth, User, ACL, Payment, AIuditor"]
    end
    subgraph DATA["Data and secrets"]
      direction LR
      PG[("<b>PostgreSQL Flexible Server</b><br/>Private, VNet-integrated<br/>plane plus named exceptions")]
      KV["<b>Key Vault</b><br/>Secrets and keys"]
      BLOB["<b>Azure Blob Storage</b><br/>Plane models and updates<br/>Managed identity"]
    end
    EDGE ~~~ ACA
    ACA ~~~ DATA
  end

  PORTALWK -. "owner APIs" .-> CPEDGE
  CF == "HTTPS, origin TLS re-encrypted" ==> LBNSG
  WGCLIENTS -- "UDP 51820" --> LBNSG
  WSSCLIENTS -- "TCP 443" --> CF
  TURNCLIENTS --> COTURN
  HAPROXY --> CPEDGE
  HAPROXY --> KC
  GWVM -- "lease state" --> PLANE
  PLANE --> PG
  OWNERS --> PG
  PLANE --> BLOB
  PUB ~~~ EXT
```

- **HTTPS.** Cloudflare terminates public TLS. `portal.hyperme.sh` is served by a
  Cloudflare Worker. `auth.hyperme.sh`, `gateway.hyperme.sh`, and API traffic
  connect to HAProxy on the edge unit over re-encrypted origin TLS; HAProxy routes
  to `controlplane-edge`, Keycloak, and other owner APIs in the internal Container
  Apps environment.
- **WireGuard and WebSocket tunnel.** Direct WireGuard uses UDP 51820 through the
  Standard Load Balancer. When UDP is blocked, WireGuard is encapsulated over
  WebSocket on HTTPS TCP 443 through Cloudflare and Edge HAProxy to Gateway.
- **coturn.** coturn on the edge unit serves STUN/TURN and TURNS for WebRTC media
  relay. Restrictive networks can reach TURNS through TCP 443 SNI passthrough on
  Edge HAProxy.
- **Data.** Plane and owner services use the private PostgreSQL Flexible Server;
  Key Vault holds secrets and keys; Plane uses Azure Blob Storage through its
  managed identity.

## 6. Target placement of API keys, tickets and Marketplace

| Component | Current state | Target |
| --- | --- | --- |
| API keys (`api-keys-service`) | Plane stores organization keys and serves create, list, update, revoke and internal validation. `api-keys-service` proxies Plane's organization key API. | Fold key storage, creation, listing and revocation into Plane and retire the proxy. Exchanging an API key for a short-lived session token stays at the auth and edge boundary, signed asymmetrically with JWKS. |
| Tickets (`hyperme-sh/ticket`) | Stateless signing and verification library used by Plane and Gateway. Ed25519 may be used today; legacy shared-key verification remains in code until removal; signing formats stay **upgradeable** per the [v0+ design paper](v0-plus-design-paper.md) (no fixed-curve mandate). | Stays a library, not a service. Plane, as the lease and host authority, signs lease tickets with the current signing key; Gateway verifies with verify-only public material so the forwarding path stays stateless. |
| Marketplace (`marketplace-service`) | Listing-only mode proxies create, list and get to Plane. The full app may still use a separate `marketplace` database until consolidation lands. | Fold catalog and listing storage and APIs into Plane, retire the separate marketplace database, and have consumers such as AI service read listings through Plane APIs. |