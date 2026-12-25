# Architecture

Engineering architecture for Hypermesh production shape, delivery across
repositories, and how Control Plane, Data Plane, and Services hand off work.

| Document | Summary |
| --- | --- |
| [delivery-shapes.md](delivery-shapes.md) | Control ↔ Plane ↔ Services boundaries, contract-then-spec delivery, feature shapes, and documentation split |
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
