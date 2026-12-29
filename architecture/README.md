# Architecture

Engineering architecture for Hypermesh production shape, delivery across
repositories, and how Control Plane, Data Plane, and Services hand off work.

| Document | Summary |
| --- | --- |
| [delivery-shapes.md](delivery-shapes.md) | Control ↔ Plane ↔ Services boundaries, contract-then-spec delivery, feature shapes, and documentation split |
| [operator-directory.md](operator-directory.md) | User and Plane responsibilities for operator edits, audit records and external actions |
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
