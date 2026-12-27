# Hypermesh database isolation, Plane dependencies, and production edge

Date: 2026-12-27

This page describes three parts of the Hypermesh architecture: how databases and the data plane are isolated among services, which services use Plane and how, and how the production edge is built on Cloudflare and Azure. It accompanies the [Hypermesh architecture v0 map](hypermesh-architecture-v0.md) and the [production compute and edge snapshot](../architecture/production-compute-and-edge.md).

## Contents

- [1. Database and data-plane isolation](#1-database-and-data-plane-isolation)
- [2. Database isolation by service](#2-database-isolation-by-service)
- [3. Plane usage and dependencies](#3-plane-usage-and-dependencies)
- [4. Plane callers and callees](#4-plane-callers-and-callees)
- [5. Production edge topology](#5-production-edge-topology)
- [6. Target placement of API keys, tickets and Marketplace](#6-target-placement-of-api-keys-tickets-and-marketplace)

## 1. Database and data-plane isolation

Each owner service has its own logical database on one private PostgreSQL Flexible Server. Plane owns the Hypermesh database, and services reach owner data through Plane APIs. The database conversion consolidates owner data behind Plane while keeping separate logical databases for Archive (events) and AIuditor on the same server. The conversion is sequenced after tagged v0 container releases are live.

```mermaid
flowchart TB
  subgraph CP["Control-plane services"]
    direction LR
    MIG["<b>Services moving to Plane APIs</b><br/>Auth, User, ACL, Payment, Storage<br/>Plane APIs plus retained SQL paths<br/>User migration is opt-in"]
    PLANE["<b>Plane</b><br/>Leases, hosts and admission<br/>Consolidated owner data APIs<br/>Database: plane"]
    OTHER["<b>Other owner services</b><br/>AIuditor, Archive (events):<br/>separate logical DBs kept<br/>API keys, Marketplace, Keycloak"]
    AITURN["<b>AI service and TURN</b><br/>Moving from the legacy event log<br/>to the HTTP event relay"]
    MIG -- "HTTP API" --> PLANE
  end

  subgraph PG["PostgreSQL Flexible Server · private, VNet-integrated · TLS verify-full"]
    direction TB
    subgraph PGDBS["Owner databases · one logical database per owner"]
      direction LR
      DBMIG[("<b>Migrating service databases</b><br/>auth, user, acl, payment<br/>Separate runtime and migration roles<br/>Managed identity authentication")]
      DBPLANE[("<b>Database: plane</b><br/>Separate runtime and migration roles<br/>service_outbox, event_inbox<br/>Consolidated domain tables")]
      DBOTHER[("<b>Other owner databases</b><br/>One database per owner<br/>aiuditor and archive (events)<br/>stay separate logical databases<br/>Keycloak identity data")]
      DBLEG[("<b>Legacy event storage</b><br/>Shared event log being retired<br/>in favor of the HTTP relay")]
    end
  end

  subgraph EV["Event delivery"]
    direction LR
    EV1["<b>1. Producer transaction</b><br/>Domain change + service_outbox<br/>committed in one transaction"]
    EV2["<b>2. Authenticated HTTP relay</b><br/>Bearer token + Idempotency-Key<br/>Retries until receiver commits"]
    EV3["<b>3. Consumer inbox</b><br/>event_inbox removes duplicates<br/>Plane, User, Payment, Archive"]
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
    STORES["<b>Other stores</b><br/>Azure Blob Storage: Plane models and updates"]
    DPW ~~~ DPT
    HOST ~~~ STORES
  end

  subgraph TARGET["Target in the database conversion · API keys, tickets and Marketplace in Plane"]
    direction LR
    TKEYS["<b>API keys → Plane</b><br/>Plane stores organization keys<br/>and serves create, list, update, revoke<br/>Fold remaining key operations in<br/>Retire the api-keys-service proxy<br/>Key exchange stays at auth/edge,<br/>signed asymmetrically (JWKS)"]
    TTICK["<b>Tickets: library, not a service</b><br/>hypermesh-ticket signs and verifies<br/>Plane holds the Ed25519 private key<br/>and signs lease tickets<br/>Gateway verifies with the<br/>Ed25519 public key only<br/>Forwarding stays stateless"]
    TMKT["<b>Marketplace → Plane</b><br/>Plane stores listings<br/>Fold catalog and listing APIs in<br/>Retire the separate<br/>marketplace database<br/>Consumers read listings<br/>via Plane APIs"]
  end

  MIG -- "PgBouncer" --> DBMIG
  PLANE -- "PostgreSQL" --> DBPLANE
  OTHER -- "PgBouncer" --> DBOTHER
  AITURN -. "legacy event log" .-> DBLEG
  DBPLANE ~~~ EV1
  EV3 ~~~ RENTER
  STORES ~~~ TKEYS

  classDef legacy stroke-dasharray:6 4;
  classDef target stroke:#1f7a4d,stroke-width:2px;
  class AITURN,DBLEG legacy;
  class TKEYS,TTICK,TMKT target;
```

Legend: solid arrows are requests or database connections; the dashed path is the legacy event log that the HTTP relay replaces; the green band is the target placement in the database conversion.

The event path is a transactional outbox, an authenticated HTTP relay, and a consumer inbox that removes duplicates by event id. Money and lease-confirmation state commit only in the owning service's transaction; events are derivative facts. WireGuard, TURN and inference traffic do not pass through the database.

The bottom band shows the target for the database conversion:

- **API keys.** API key storage, creation, listing and revocation live in Plane, and the standalone `api-keys-service` proxy is retired. Plane keeps the key records, while exchanging an API key for a short-lived session token stays at the auth and edge boundary and uses asymmetric signing with JWKS.
- **Tickets.** The ticket package is a stateless Ed25519 signing and verification library, not a service. Plane, as the lease and host authority, signs lease tickets with the Ed25519 private key, and Gateway verifies them with only the Ed25519 public key, so the forwarding path stays stateless and Gateway can verify but not sign lease tickets.
- **Marketplace.** Marketplace catalog and listing storage and APIs move into Plane, the separate `marketplace` database is retired, and consumers such as AI service read listings through Plane APIs.

## 2. Database isolation by service

| Service | Database | Isolation | Target in the database conversion |
| --- | --- | --- | --- |
| Plane | `plane` | Own database; separate runtime and migration roles; managed identity authentication | Owns consolidated owner data, including API keys and Marketplace listings |
| Auth | `auth` | Own database; separate runtime and migration roles | Uses Plane APIs for issuance records and events |
| User | `user` | Own database and schema; separate runtime and migration roles | Optional Plane-only runtime |
| ACL | `acl` | Own database and schema; separate runtime and migration roles | Uses the Plane policy store over HTTP |
| Payment | `payment` | Own database; separate runtime and migration roles | Uses the Plane budget API |
| Storage (`controlplane-core`) | None of its own | Calls Plane over HTTP | Plane API; Azure Blob Storage for provider operations |
| AIuditor | `aiuditor` | Own database; separate runtime and migration roles | Keeps a separate logical database on the same server |
| Archive (events) | `archive` | Own database; separate runtime and migration roles | Keeps a separate logical database on the same server, behind its HTTP API |
| Keycloak | `keycloak` | Own database | Identity provider data |
| API keys (`api-keys-service`) | `api_keys` | Own database; proxy in front of Plane's organization key API | Fold key storage, creation, listing and revocation into Plane and retire the proxy and database |
| Marketplace (`marketplace-service`) | `marketplace` | Own database; listing-only mode proxies to Plane | Fold catalog and listing storage and APIs into Plane and retire the database |
| AI service | `ai` | Own database | Read listings through Plane APIs |
| TURN | `turn` | Own database | Move from the legacy event publisher to the HTTP relay |
| Tickets (`hyperme-sh/ticket` library) | None | Stateless library | Stays a library; Plane signs lease tickets, Gateway verifies with the public key |
| Gateway | None | No local database | Verifies lease tickets with only the Ed25519 public key |

Each owner database has separate runtime and migration roles, and services authenticate with managed identities where configured.

## 3. Plane usage and dependencies

Plane is the central control API. User, Payment, AIuditor and ACL both call Plane and receive calls from it.

```mermaid
flowchart TB
  subgraph IN["Inbound callers"]
    direction TB
    C1["<b>controlplane-edge</b><br/>CLI, Portal and VS Code · authenticated proxy"]
    C2["<b>Host agent</b><br/>Device credential · /agent/ routes"]
    C3["<b>Gateway</b><br/>Service credential<br/>Verifies lease tickets with Ed25519 public key"]
    C4["<b>Auth, User, ACL</b><br/>Scoped bearer tokens"]
    C5["<b>Payment</b><br/>Scoped bearer tokens · budgets and events"]
    C6["<b>AIuditor</b><br/>Operator JWT or service credential"]
    C7["<b>Storage, Marketplace, API keys</b><br/>Service credentials<br/>Target: Marketplace and API keys fold into Plane"]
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
    N3["<b>AI service</b><br/>Calls ACL and User<br/>Reads listings through Plane APIs (target)"]
    N4["<b>VS Code extension, Visor</b><br/>VS Code: Edge and Gateway<br/>Visor: mainly Conductor"]
  end
  subgraph TARGET["Target · API keys, tickets and Marketplace in Plane"]
    direction LR
    T1["<b>API keys → Plane API</b><br/>Callers use Plane's key API directly<br/>Retire api-keys-service proxy<br/>Plane owns key records<br/>Exchange for a session token stays<br/>at auth/edge with asymmetric<br/>signing (JWKS)"]
    T2["<b>Tickets: Plane signs, Gateway verifies</b><br/>hypermesh-ticket stays a library<br/>Plane signs lease tickets as the<br/>lease and host authority<br/>Gateway holds only the<br/>Ed25519 public key"]
    T3["<b>Marketplace → Plane API</b><br/>Catalog and listing APIs move to Plane<br/>Marketplace stops proxying listings<br/>Consumers read listings through<br/>Plane APIs<br/>Separate marketplace database retired"]
  end
  NODIRECT ~~~ TARGET
  D7 ~~~ N1

  classDef target stroke:#1f7a4d,stroke-width:2px;
  class T1,T2,T3 target;
```

Legend: solid arrows are synchronous HTTP calls; two-headed arrows mark services that both call Plane and receive calls from it (User, Payment, AIuditor, and ACL optionally); the dashed arrow to the event receiver is asynchronous event delivery.

The bottom band shows the target. API key callers go straight to Plane's key API once the `api-keys-service` proxy is retired, and the API-key session exchange stays at the auth and edge boundary with asymmetric signing. Plane signs lease tickets with the Ed25519 private key, and Gateway verifies them with the public key only. Marketplace listing traffic is served by Plane, and consumers read listings through Plane APIs.

## 4. Plane callers and callees

| Direction | Service | Protocol | Responsibility |
| --- | --- | --- | --- |
| Inbound | controlplane-edge | HTTP proxy to `/api/v1/hypermesh`; user JWT or API key | Public entry for CLI, Portal browser and VS Code extension. |
| Inbound | Host agent | HTTPS; device credential | Heartbeats, jobs, tunnel negotiation and results under `/api/v1/hypermesh/agent/`. |
| Inbound | Gateway | HTTP; service credential | Pulls tickets and tunnel state, checks lease control, posts metrics. Verifies lease tickets locally with only the Ed25519 public key; Plane keeps the signing key. |
| Inbound | Auth | HTTP; scoped bearer token | Writes token-issuance records and derivative events. |
| Inbound | User | HTTP; bearer token | Reads Plane data for User predicates; optional Plane-only runtime. |
| Inbound | ACL | HTTP; separate read, write and user-created bearer tokens | Stores and reads tenant policies and directory data. |
| Inbound | Payment | HTTP; separate scoped bearer tokens | Budget operations, outcome reads and payment outcome delivery. |
| Inbound | AIuditor | HTTP; operator JWT or service credential | Reads devices, leases and checkout principals; creates auditor tickets. |
| Inbound | Storage (`controlplane-core`) | HTTP; bearer token | Manages tenant storage providers. |
| Inbound | Marketplace | HTTP; service credential | Plane-backed listing API for create, list and get in listing-only mode. Target: fold catalog and listing APIs into Plane. |
| Inbound | API keys | HTTP; API key or service credential | Proxy for Plane's organization key API. Target: callers use Plane directly. Exchanging an API key for a short-lived session token stays at auth/edge with asymmetric signing (JWKS). |
| Inbound | Conductor | HTTP; accounting token | Registers lease reservations. |
| Inbound | Orchestrator | HTTP; renter API key | Reads host tickets and opens leases. No database. |
| Outbound | User service | HTTP; bearer token | Resolves host identity, organization, billing context and key authority. |
| Outbound | Payment service | HTTP; bearer token | Checks lease payment. A separate event relay sends committed lease outcomes. |
| Outbound | AIuditor | HTTP; service credential | Fulfills contracts, reads certification suites and requests private-model admission. |
| Outbound | ACL service | HTTP; service credential | Reads agent delegation snapshots. |
| Outbound | Pricing | HTTP; service credential | Calculates prices without storing state. |
| Outbound | Event receiver and Archive | HTTPS events; producer bearer tokens | Delivers committed device, job and lease-boundary facts. |
| Outbound | Azure Blob Storage | HTTPS; Plane managed identity | Stores private model uploads and issues read-only SAS links for host updates. |
| Indirect | Pricing, Oracles, TURN, Keycloak | No outbound Plane call | Pricing receives Plane calls. TURN serves relay credentials. Keycloak authenticates people. |
| Indirect | AI service | HTTP to ACL and User | Target: read listings through Plane APIs. |
| Indirect | Tickets (`hyperme-sh/ticket` library) | Library call; Ed25519 | Not a service. Plane signs lease tickets with the Ed25519 private key; Gateway verifies with the public key only. |
| Indirect | VS Code extension and Visor | VS Code through Edge and Gateway; Visor mainly through Conductor | Indirect Plane users. |

## 5. Production edge topology

Cloudflare is the public TLS edge for `hyperme.sh`. Cloudflare forwards HTTPS to the unified Hypermesh Edge scaling unit on Azure, where HAProxy terminates origin TLS and routes requests to the internal owner services on Azure Container Apps. Hosts and renters also reach Gateway over WireGuard, directly on UDP 51820 or encapsulated over WebSocket on TCP 443, and TURN clients reach coturn on the edge unit.

```mermaid
flowchart TB
  subgraph PUB["Public edge"]
    direction TB
    USERS["<b>Internet users</b><br/>Browsers, CLI, Portal"]
    CF["<b>Cloudflare · hyperme.sh</b><br/>Public TLS edge<br/>Proxied hostnames<br/>Full (Strict) origin TLS"]
    USERS --> CF
  end

  subgraph EXT["Direct paths outside Cloudflare"]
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
      PORTAL["<b>Portal</b><br/>Operator console"]
      KC["<b>Keycloak</b><br/>Sign-in and identity"]
      PLANE["<b>Plane</b><br/>Control API, leases, host agents"]
      OWNERS["<b>Other owner services</b><br/>Auth, User, ACL, Payment, AIuditor"]
    end
    subgraph DATA["Data and secrets"]
      direction LR
      PG[("<b>PostgreSQL Flexible Server</b><br/>Private, VNet-integrated<br/>Separate owner databases")]
      KV["<b>Key Vault</b><br/>Secrets and keys"]
      BLOB["<b>Azure Blob Storage</b><br/>Plane models and updates<br/>Managed identity"]
    end
    EDGE ~~~ ACA
    ACA ~~~ DATA
  end

  CF == "HTTPS, origin TLS re-encrypted" ==> LBNSG
  WGCLIENTS -- "UDP 51820" --> LBNSG
  WSSCLIENTS -- "TCP 443" --> CF
  TURNCLIENTS --> COTURN
  HAPROXY --> CPEDGE
  HAPROXY --> PORTAL
  HAPROXY --> KC
  GWVM -- "lease state" --> PLANE
  PLANE --> PG
  OWNERS --> PG
  PLANE --> BLOB
  PUB ~~~ EXT
```

- **HTTPS.** Cloudflare terminates public TLS and connects to HAProxy on the edge unit over re-encrypted origin TLS. HAProxy routes `auth`, `portal`, `gateway` and API traffic to `controlplane-edge`, Portal, Keycloak and the other owner services in the internal Container Apps environment.
- **WireGuard and WebSocket tunnel.** Direct WireGuard uses UDP 51820 through the Standard Load Balancer. When UDP is blocked, WireGuard is encapsulated over WebSocket on HTTPS TCP 443 through Cloudflare and Edge HAProxy to Gateway.
- **coturn.** coturn on the edge unit serves STUN/TURN and TURNS for WebRTC media relay. Restrictive networks can reach TURNS through TCP 443 SNI passthrough on Edge HAProxy.
- **Data.** Plane and the owner services use the private PostgreSQL Flexible Server, Key Vault holds secrets and keys, and Plane uses Azure Blob Storage through its managed identity.

## 6. Target placement of API keys, tickets and Marketplace

| Component | Current state | Target |
| --- | --- | --- |
| API keys (`api-keys-service`) | Plane stores organization keys and serves create, list, update, revoke and internal validation. `api-keys-service` proxies Plane's organization key API. | Fold key storage, creation, listing and revocation into Plane and retire the proxy and the `api_keys` database. Exchanging an API key for a short-lived session token stays at the auth and edge boundary, signed asymmetrically with JWKS. |
| Tickets (`hyperme-sh/ticket`) | Stateless Ed25519 signing and verification library used by Plane and Gateway. | Stays a library, not a service. Plane signs lease tickets as the lease and host authority with the Ed25519 private key; Gateway verifies with only the Ed25519 public key. |
| Marketplace (`marketplace-service`) | Listing-only mode proxies create, list and get to Plane. The full app uses its own `marketplace` database. | Fold catalog and listing storage and APIs into Plane, retire the `marketplace` database, and have consumers read listings through Plane APIs. |
