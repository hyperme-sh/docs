# Delivery shapes: Control Plane, Data Plane, and Services

Hypermesh ships as cooperating repositories. This page describes how work
crosses those boundaries: where state lives, how contracts move, which delivery
sequence to follow, and where documentation belongs.

For deployment topology see
[production compute and edge](production-compute-and-edge.md). For operator
narrative see [public bundle](../public-bundle/README.md).

## Three layers

```mermaid
flowchart LR
  subgraph control [Control Plane]
    cp[Identity, policy, billing, ledger, portal APIs]
  end
  subgraph data [Data Plane — hyperme-sh/plane]
    pl[Schema, migrations, lease and host state, handoff APIs and events]
  end
  subgraph services [Services]
    sv[Gateway, host, visor, domain apps, models and runners]
  end
  cp <-->|read, configure, enforce| pl
  pl <-->|typed contracts| sv
  cp -->|configure and verify| sv
```

**Data Plane ([hyperme-sh/plane](https://github.com/hyperme-sh/plane)).** The
conscious data and transaction boundary between Control and Services. Plane owns
most internal service data and several storage kinds behind typed APIs. Plane
holds tenant-scoped persistence for hosts, devices, leases, tickets, catalog
entries, and the outbox events that announce state changes. Schema and migrations
live here. New and migrating database access should go through **pgbalancer**
when possible; some services still use direct SQL or are only partly converted
(unfinished work). Cross-service handoffs use Plane-typed HTTP APIs and versioned
event payloads defined at this boundary. See
[v0+ design paper D19](../design/v0-plus-design-paper.md#d19-data-plane-and-control-plane).

**Control Plane.** A set of services (user, auth, ACL, payment, verification,
portal, and related owners) that read and configure Plane, enforce identity and
policy, run billing and ledger logic, and expose renter and operator APIs.
Spanopticon renders the runnable plane from service images; Control does not
replace Plane as the source of lease and host truth.

**Services.** Runtimes and domain products that execute work on behalf of
renters and hosts: gateway, host agent, visor, model runners, orchestration, and
domain applications such as [s3r.ch](https://github.com/FyberLabs/s3r.ch) and
Squad (conductor). Services implement behavior; when they share state with
peers they do it through Plane contracts or Control policy, not ad hoc databases.

**Spanopticon ([hyperme-sh/spanopticon](https://github.com/hyperme-sh/spanopticon)).**
Spanopticon is deployment and integration tooling, not a runtime service in the
plane. It turns service images into Compose and Kubernetes manifests, qualifies
bundles, and hosts integration scenarios that exercise Control, Plane, and
Services together. Profiles, enterprise, and service-requirements templates in
Spanopticon describe which services may reach which data stores (see design paper
D21). A cross-repo change is not done until the relevant Spanopticon scenario
passes on the integration lane registered against `main`.

## Contract-then-spec delivery sequence

Cross-repo features follow a fixed order. Skip any step that does not apply to
the feature shape (for example, a host-only fix does not need a Plane schema
change).

| Step | Owner | Outcome |
| --- | --- | --- |
| 1. Infra | [FyberLabs/infra](https://github.com/FyberLabs/infra) | Shared secrets, environments, deploy hooks, and fixture bindings the scenario needs. |
| 2. Plane contract | [hyperme-sh/plane](https://github.com/hyperme-sh/plane) | Migrations, APIs, and event schemas for new or changed shared state. |
| 3. Spanopticon draft executable spec | [hyperme-sh/spanopticon](https://github.com/hyperme-sh/spanopticon) | Scenario, manifest, or adapter stubs that will fail until implementation lands. |
| 4. Service or Control implementation | Owning service repositories | Product code and unit or contract tests. |
| 5. Spanopticon merge green | Spanopticon | Integration lane passes with the new scenario on `main`. |
| 6. Docs | [hyperme-sh/docs](https://github.com/hyperme-sh/docs) | Public architecture, roadmap status, and cross-service contracts updated. |
| 7. Optional marketing | hyperme.sh site or product copy | Customer-facing claims only after Docs reflects measured behavior. |

Plane merges should not break independently deployed peers: migrations stay
additive when possible, and event versions remain compatible or explicitly
versioned.

## Feature shapes to delivery shapes

Use this table to choose repositories and which steps in the sequence apply.
**Delivery shape** is the smallest set of PRs that can merge in dependency order
without hand-waving cross-service behavior.

| Feature shape | Primary owners | Typical delivery shape (repos and steps) |
| --- | --- | --- |
| Visor changes | hyperme-sh/visor, Control (auth, ACL) | Infra (if new secret or channel) → Spanopticon manifest or desktop scenario → Visor implementation → Spanopticon green → Docs feature page + roadmap if customer-visible. Plane only when lease or ticket semantics change. |
| Host compatibility | hyperme-sh/host, hyperme-sh/plane | Plane contract if enrollment or job schema changes → Host implementation → Spanopticon host or certification scenario → Docs (hardware class or host guide). |
| Models and runners | hyperme-sh/plane, hyperme-sh/host, runner images | Plane catalog or runner registry contract → Infra image channels if needed → Host and runner implementation → Spanopticon catalog or inference scenario → Docs catalog and certification pages. |
| Domain services (s3r.ch, Squad) | FyberLabs/s3r.ch, hyperme-sh/conductor, Control, Plane | Infra bindings for the service plane → Plane contract only for shared lease, identity, or payment hooks → Spanopticon scenario spanning domain service and gateway or control APIs → Service implementation → Spanopticon green → Docs in both domain repo and this repo for shared contracts. |
| Market improvements | hyperme-sh/marketplace-service, hyperme-sh/plane, payment | Plane or payment event contract → Marketplace implementation → Spanopticon accounting or purchase scenario → Docs public bundle or design note. |
| Portal user flows and dashboards | hyperme-sh/controlplane-portal, Control services | Control API changes → Portal UI → Spanopticon browser or portal scenario where one exists → Docs operator or control-plane pages. |
| Payments | hyperme-sh/payment-service, hyperme-sh/plane, billing | Plane lease or outcome contract → Payment service ACID commits and outbox → Spanopticon accounting scenario → Docs [payments](../public-bundle/payments.md) and roadmap. |
| User data and identity | hyperme-sh/user-service, ACL, auth, hyperme-sh/plane | Plane contract when grants or tenant scope change → Owning identity service → Spanopticon startup or login scenario → Docs control-plane identity sections. |

When in doubt, add the Spanopticon scenario before the last service PR merges,
so the scenario fails for the right reason instead of shipping without coverage.

## Where documentation lives

Documentation is split by audience and scope. Both sides link to each other.
Write each design choice once; link instead of copying.

| Scope | Location | Contents |
| --- | --- | --- |
| Private research | `hyperme-sh/research` (private) | Market research and competitive analysis. Not copied into public repos. |
| Service-local implementation | `<service-repo>/docs/features/<slug>.md` | Endpoints, configuration, failure modes, and release notes for that repository. Updated in the same PR as the code change when behavior changes. |
| Cross-service design and operator docs | This repository (`hyperme-sh/docs`) | Architecture, current design determinations ([v0+ design paper](../design/v0-plus-design-paper.md)), event and API contracts at the Plane boundary, roadmap status ([planning/roadmap.md](../planning/roadmap.md)), and operator-facing bundles under `public-bundle/` and `design/`. |

The former `hyperme-sh/hypermesh-docs` repository is retired. **Linking rule.**
A service feature page names the Plane events or APIs it depends on and links to
the matching section in this repository. A document here that describes a handoff
links to the implementing service’s `docs/features/<slug>.md` for operational
detail.

**Roadmap.** The [public roadmap](../planning/roadmap.md) lists customer-facing
capabilities, horizon, status, owning repository, and a link to detail. Issue
backlogs stay in the owning repository.

## Related pages

| Topic | Document |
| --- | --- |
| Production topology | [production-compute-and-edge.md](production-compute-and-edge.md) |
| Control plane API surface | [control-plane.md](../public-bundle/control-plane.md) |
| Spanopticon deployment | [Spanopticon deployment](https://github.com/hyperme-sh/spanopticon/blob/main/docs/deployment.md) |
| Service map (draft) | [hypermesh-architecture-v0.md](../design/hypermesh-architecture-v0.md) |

## s3r.ch static delivery

s3r.ch ships as a **static site** (see design paper D11). The
[static client](https://github.com/FyberLabs/s3r.ch/blob/master/docs/features/static-client.md)
runs in the browser. Authenticated operations and the tenant's Gun peer are
served from the Spanopticon-rendered service plane, not from the static bundle.
Plane owns persistent SQL operations. Static publication on Cloudflare Workers
leaves peer paths and identity-provider configuration separate from backend
containers.

On the TEST forum, the [signed-in browser](https://github.com/FyberLabs/s3r.ch/blob/master/docs/features/test-room-integrations.md)
can check a sample public attestation. Keycloak grants the enrolled TEST
session `oracles:attest`. Edge binds the tenant and forwards the request to
[Oracles](https://github.com/hyperme-sh/oracles/blob/main/docs/features/browser-attestation.md).
The mock returns an observation and digest. The check uses no live provider,
stores no records and grants no access to room content.

[Infra's Workers Assets workflow](https://github.com/FyberLabs/infra/blob/main/docs/features/s3rch-assets.md)
selects the site source from a successful TEST deployment. Production uses
the same source with public production settings. The site and issuer preserve
the exact sign-in path, including its trailing slash. Both production hosts
serve the same static app.
