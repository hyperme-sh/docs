# Planes and deployment

A **plane** is a set of services that share identity, tenant scope, events,
and operations contracts. Each service owns its API and its database.
Neighbors call the API or consume versioned events. They do not read another
service's tables.

Hypermesh 1.x runs as one control plane with one enroll URL, plus as many
inference gateways as the traffic needs. The lease is a ticket on one
WireGuard peer. Customers call HTTPS. Hosts join that peer.

[Spanopticon](https://github.com/hyperme-sh/spanopticon) is deployment and
integration tooling: it holds the manifest generator and the Compose and
Kubernetes templates for a plane. It is not a network-facing product service.
This page describes how Hypermesh uses that shape. It does not repeat the
generator manual. Spanopticon's packaging release pattern is not yet decided;
see [v0+ design paper D24](../design/v0-plus-design-paper.md#d24-spanopticon-is-deployment-integration).

## How a Hypermesh plane maps onto Spanopticon

Spanopticon treats a plane as configuration: service image channels,
endpoint routing, identity issuer and audience, tenant policy, event
transport, and storage. The hosted **TEST** environment is a live Spanopticon Compose stack on the
latest semver-tagged service images. It refreshes about every fifteen minutes,
queuing updates while integration tests run. TEST services follow their moving
channel independently. Production uses its configured promotion policy. Digests
identify and verify binaries separately from deployment selection.

The generator inspected on 2026-11-12 still rejects tag references. Tag support
is a pending owner change; do not use this guide as a claim that the migration
is complete. Update the generator and consumer contracts before using the new
selection method. The generator does not provision credentials or publish images.

Read these before rendering a plane:

- [Architecture](https://github.com/hyperme-sh/spanopticon/blob/main/docs/architecture.md)
- [Generate a deployment](https://github.com/hyperme-sh/spanopticon/blob/main/docs/deployment.md)
- [Runtime contract](https://github.com/hyperme-sh/spanopticon/blob/main/docs/runtime-contract.md)
- [Deployment bundles](https://github.com/hyperme-sh/spanopticon/blob/main/docs/deployment-bundles.md)
- [Template release channels](https://github.com/hyperme-sh/spanopticon/blob/main/docs/releases.md)

A Hypermesh plane fills that template with these roles.

| Role | What runs | Template or machine |
|---|---|---|
| Identity and users | OIDC (Keycloak), user and organization records, ACL | Control-plane services rendered from Spanopticon templates. Code READMEs: [auth-service](https://github.com/hyperme-sh/auth-service), [user-service](https://github.com/hyperme-sh/user-service). |
| Edge | HTTP routing onto control-plane APIs. Public catalog and class reads, authenticated product routes. Chat is not on this proxy. | [controlplane-edge](https://github.com/hyperme-sh/controlplane-edge). |
| Payments | USD card payments through Stripe Connect's card payment flow, Connect transfers, weekly bank payouts | Payment service, same plane. Behavior: [Payments](payments.md). |
| Hypermesh product | Classes, devices, certification, catalog, leases, host jobs, payout-due events | Hypermesh product service. API: [Control plane API](control-plane.md). |
| Inference gateway | WireGuard peer and chat proxy | [hypermesh-gateway](https://github.com/hyperme-sh/hypermesh-gateway), one or more replicas. The product service assigns hosts. |
| Host | Agent, tunnel, inference container | A separate machine. [hypermesh-host](https://github.com/hyperme-sh/hypermesh-host). Not a copy of the plane template. |

The hosted Hypermesh market is one marketplace tenant on one plane. Host shops
are organizations inside that tenant. A second plane is a separate enrollment,
with its own identity and its own database, not a second schema inside the
first.

## WireGuard and several planes

A host enrollment has one WireGuard interface, one host key, and one peer.
That peer is the gateway the control plane assigned. The lease is a ticket on
the peer. `GET /api/v1/hypermesh/agent/tunnel` may return the current
`tunnel_id` and `lease_id`. Those fields do not rotate the peer.

A host that works with more than one plane keeps that same interface and host
key, and adds one peer per plane enrollment. Each peer uses its own
non-overlapping overlay prefix. The lease is still a ticket on one peer.
Customers still do not receive WireGuard keys.

A host owner who wants a harder split enrolls that plane in its own network
namespace, with its own interface and key. That enrollment still has one peer.

Hypermesh 1.x with a single enrollment is the one-peer case. Neighbor
discovery between hosts is not part of enrollment. The host applies the peer
record the plane wrote.

## What an operator deploys

1. Use a Spanopticon generator that supports the configured service channel
   references, then render the plane. TEST follows its moving channel;
   production retains its authorized promotion policy. Verify resolved binaries
   separately. Follow the owning deployment checklist before sending traffic.
2. Configure identity, tenant id, event transport, database, and Stripe for
   that plane in the service repositories' own settings. Credentials stay in
   the operator's secret store. They are not template fields to commit.
3. Run at least one gateway with kernel WireGuard, the `hm_gw_` credential,
   and ticket-signing trust pointed at the same plane. Userspace WireGuard is
   a fallback where the kernel module is absent.
4. Enroll hosts into that plane with the host installer. See [Hosts](hosts.md).
5. Point renter clients at the plane's API host for catalog and lease, and at
   the gateway's chat host for completions.

A single test VM may run the control plane and one gateway together. On Fyber
production, stateless control-plane APIs run on private container apps inside
the Azure VNet. HAProxy, STUN/TURN, and gateway replicas share a dedicated Edge
fleet behind a load balancer; those APIs are not exposed on the public internet.
Public HTTPS reaches only the marketing sites, `auth.hyperme.sh`,
`portal.hyperme.sh`, and `gateway.hyperme.sh` through Cloudflare. Hosts and
conductors prefer WireGuard UDP 51820 to the gateway tier; when UDP is blocked,
they use encapsulated WireGuard over HTTPS on TCP 443 via `gateway.hyperme.sh`.
Before the tunnel is up, the host agent enrolls, heartbeats, fetches its peer,
and pulls jobs over the same public HTTPS control-plane API it uses at install
time (see [Hosts](hosts.md)). Completions stay on the gateway hop.

Domain events (`controlplane.events.v1`) travel between services through each service's outbox and an authenticated HTTP relay inside the plane. They are
not the gateway hop and they are not the host heartbeat.

## What this page leaves in Spanopticon

Service channel configuration, Compose and Helm output, binary verification, and
template release channels are Spanopticon documents. Service install, test,
and version notes are the service READMEs. This bundle stays the Hypermesh
narrative on top of both.
