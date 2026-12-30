# Production compute and edge (2026-12-10)

Snapshot of Fyber-owned Hypermesh production topology. For operator narrative
see [planes.md](../public-bundle/planes.md) and
[production details in the v0+ design paper](../design/v0-plus-design-paper.md).

Implementation trackers:

- Owner services on ACA:
  [FyberLabs/infra#4820](https://github.com/FyberLabs/infra/issues/4820),
  [FyberLabs/infra#4830](https://github.com/FyberLabs/infra/issues/4830)
  (Keycloak on ACA with PostgreSQL cache clustering).
- Unified Edge scaling unit:
  [FyberLabs/infra#4821](https://github.com/FyberLabs/infra/issues/4821).
- s3r.ch browser TURN client behavior:
  [FyberLabs/s3r.ch#877](https://github.com/FyberLabs/s3r.ch/issues/877).

## 1. Stateless owner HTTP on Azure Container Apps

Stateless Hypermesh owner services run as twelve-factor OCI containers on
**Azure Container Apps Consumption** in environment `cae-pano-prod-owners`, a
**VNet-internal** environment (no public internet-facing environment endpoint).

**Ingress.** Every owner app stays off the public internet. Within the internal
environment:

- **Internal app ingress** — east-west calls between apps in the same
  environment (for example relay → inbox).
- **External app ingress on an internal environment** — reachable only from the
  VNet through the environment load balancer. Use this for owner APIs that Edge
  HAProxy and service relays on the VNet must call.

Do not publish owner Container Apps on an internet-exposed environment.

The owner set includes at least: `user`, `auth-service`, `plane`, `payment`,
`verification`, `access`, `pricing`, `marketplace`, `ai`, `api-keys`, `acl`,
`ticket`, `aiuditor`, **Keycloak**, owner **PostgreSQL Flexible Server** access
paths, and **Victoria** (metrics/logs). Nothing in this plane is reachable from
the public internet without going through the allowed public surfaces in
section 4.

- **Rollouts:** tag-only `image:vX.Y.Z` on each service's deploy workflow.
- **Portability:** the same containers are the unit a thin Helm chart can target
  later for customer Kubernetes.
- **Keycloak:** runs on ACA with `KC_CACHE=ispn` and `JDBC_PING` against owner
  PostgreSQL for cache/session coordination across replicas.

Callers on the VNet reach owner APIs through **external ingress on the internal
environment**. `controlplane-edge` exposes public HTTPS only for the hostnames
in section 4.

## 2. Unified Hypermesh Edge scaling unit

**HAProxy**, **coturn**, and **hypermesh-gateway** share one **Edge scaling
unit**:

| Layer | Shape |
| --- | --- |
| Baseline | One always-on `B2s_v2` VM |
| Scale-out | `0→N` `D4s` instances on a **Flexible VMSS** behind a **Standard Azure Load Balancer** |
| Packaging | Separate containers per service on each node; tag-only `image:vX.Y.Z` rollouts |
| WireGuard peers | Centralized PostgreSQL-backed peer sync via **wgctrl** |

Each service exposes **liveness** and **readiness** probes. ACA uses built-in
HTTP/TCP probes for owner apps. Edge uses Standard LB health probes plus the
VMSS **Application Health** extension for each service container.

Gateway replicas remain stateless for traffic; pause, drain, and peer assignment
state live in plane PostgreSQL.

## 3. Conductor, host, and gateway transport

- **Primary:** direct **UDP 51820** WireGuard through the Standard LB.
- **Fallback:** **HTTPS / WebSocket-encapsulated WireGuard on TCP 443** through
  Edge HAProxy when UDP 51820 is blocked.
- **Conductor ↔ gateway (post-mesh):** control traffic rides **inside the
  WireGuard mesh**.
- **Host bootstrap (pre-mesh):** public HTTPS control-plane API (enroll,
  heartbeat, jobs, tunnel) through Cloudflare → Edge HAProxy → owner APIs.
  See [hosts.md](../public-bundle/hosts.md).
- **Host control (post-mesh):** the agent may use HTTPS over the tunnel.

`gateway.hyperme.sh` serves renter HTTPS APIs and the tunnel fallback on 443.

## 4. External port and protocol surface

### Public HTTPS (TCP 443 through Cloudflare)

| Host | Backend role |
| --- | --- |
| `fyberlabs.com`, `hyperme.sh`, `s3r.ch`, Windage managed customer site, `brewnix.com` | Marketing / product web |
| `auth.hyperme.sh` | Identity |
| `portal.hyperme.sh` | Hypermesh portal on Cloudflare Workers (OpenNext) |
| `api.hyperme.sh` | Portal API through Edge HAProxy |
| `gateway.hyperme.sh` | Renter API + HTTPS-proxied WireGuard tunnel fallback |

The portal Worker serves login, signup and dashboard routes. Login and signup
redirect to the issuer at `auth.hyperme.sh`. The Worker calls public API routes
through Edge. HAProxy does not need a portal container origin. Gateway retains
`https://portal.hyperme.sh` as a browser origin for cross-origin requests.
The marketing Worker serves the apex and www independently.

Web and static delivery: [design paper D11](../design/v0-plus-design-paper.md#d11-runtime-ownership-and-web-delivery).

The FyberLabs website can use a dedicated Cloudflare Access identity for
Odoo session authentication and dataset calls. Staff sign in with Entra.
Odoo still checks the website account and its permissions. See the
[Infra Access policy](https://github.com/FyberLabs/infra/blob/main/docs/features/website-odoo-access.md)
and [website runtime contract](https://github.com/FyberLabs/website/blob/main/docs/features/cloudflare-workers.md#production-erp-access)
(repository access required).

**HTTP origin policy.** Fyber production HTTP/HTTPS backends behind Cloudflare
accept **Cloudflare only** (restriction plus header check,
[infra #741](https://github.com/FyberLabs/infra/issues/741)). That policy applies
to **HTTP and HTTPS application routes**, not to WireGuard UDP, STUN/TURN, or
TURNS passthrough on the Edge unit.

| Traffic | Notes |
| --- | --- |
| WireGuard **UDP 51820** | Datagrams to the Standard LB |
| STUN/TURN **UDP/TCP 3478**, **TCP 5349** | Not proxied as ordinary Cloudflare HTTP |
| **TCP 443 SNI passthrough** to Coturn TURNS | TLS passthrough to coturn |
| Relay **UDP 49152–65535** | Media on per-node public IPs |

### Coturn (STUN/TURN)

| Path | Ports / behavior |
| --- | --- |
| Direct STUN/TURN | **UDP and TCP 3478** |
| TURNS | **TCP 5349** |
| Restrictive networks | **TCP 443 SNI passthrough** on Edge HAProxy → Coturn TURNS |
| Media relay | **UDP 49152–65535** on each Edge VMSS node's instance-level public IP |

## 5. What this snapshot does not change

- TEST and standard Compose/Helm bundles still use HAProxy as the TLS edge.
- Plane owns the Hypermesh database; services use Plane APIs.
- Image selection by version tag, not digest as the deployment selector.
- Cloudflare remains the public edge in front of Azure for proxied hostnames.