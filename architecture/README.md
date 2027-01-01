# Architecture

Engineering architecture for Hypermesh production shape, delivery across
repositories, and how Control Plane, Data Plane, and Services hand off work.

| Document | Summary |
| --- | --- |
| [delivery-shapes.md](delivery-shapes.md) | Control ↔ Plane ↔ Services boundaries, contract-then-spec delivery, feature shapes, and documentation split |
| [operator-directory.md](operator-directory.md) | User and Plane responsibilities for operator edits, audit records and external actions |
| [organization-memberships.md](organization-memberships.md) | Organization grants, billing selection and revocation across User and Plane |
| [production-compute-and-edge.md](production-compute-and-edge.md) | Azure Container Apps owners, unified Edge scaling unit, Cloudflare origins |

Start from the [repository README](../README.md) for the full doc map.

## Service status

The [Fyber Labs status page](https://status.fyberlabs.com) runs on a separate
Cloudflare Worker so that a marketing site outage does not take down the
page. Public results cover the Fyber Labs, Hypermesh, Brewnix, s3r.ch and
GitLab endpoints. The page reports HTTPS reachability. A successful check
does not establish that every application feature works.

[Status Worker feature and operating contract](https://github.com/FyberLabs/infra/blob/main/docs/features/status-worker.md)
(infrastructure repository access required).

The Worker sends observations to the Spanopticon API using a tenant-scoped
service key. Plane retains batches in PostgreSQL and returns up to 24 hours
of history. See the [Plane probe contract](https://github.com/hyperme-sh/plane/blob/main/docs/features/status-probes.md)
for the read and write permissions.

## Fleet benchmark verification

For [host certification](../public-bundle/hosts.md), Plane assigns a benchmark
and records the approved verifier key. Host submits the measurement to Oracles.
Oracles checks the machine identity and active assignment with Plane before
signing. Host relays the signed result to Plane, which verifies the signature
and applies the publication criteria. Test and production use separate keys.
Only Oracles receives the private signing keys.

See the [Oracles verifier](https://github.com/hyperme-sh/oracles/blob/main/docs/features/fleet-verifier.md),
[Plane host setup](https://github.com/hyperme-sh/plane/blob/main/docs/features/host-setup.md)
and [verifier key delivery](https://github.com/FyberLabs/infra/blob/main/docs/features/fleet-verifier.md)
for implementation details (repository access required).
