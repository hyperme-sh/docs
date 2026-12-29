# Hypermesh public docs

This directory is the public operator and developer narrative for Hypermesh.
It describes the two products, the control-plane API, the inference gateway,
host enrollment, payments, how a Hypermesh plane sits on Spanopticon
templates, and the self-hosted deployment shapes.

This bundle is the public operator and developer narrative. Architecture
snapshots, roadmaps, and the v0+ design paper live alongside it in the
[docs repository root](../README.md). Standing engineering rules live in
[FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md).

Where docs live (each choice is written once; see the
[repository README](../README.md)):

| Home | What it holds |
|---|---|
| This bundle and sibling folders in `hyperme-sh/docs` | Public design and operator narrative for Hypermesh. |
| [Spanopticon](https://github.com/hyperme-sh/spanopticon) | Compose and Helm deployment integration and templates for a service plane. |
| Each service repository | That service's code, package version, and feature docs. |
| `hyperme-sh/research` (private) | Market research; not published in this repository. |

Start here:

- [How Hypermesh works](product.md)
- [Control plane API](control-plane.md)
- [Build a compatible operator](operator-protocol.md)
- [Inference gateway](inference-gateway.md)
- [Planes and deployment](planes.md)
- [Deployment scenarios](deployment-scenarios.md)
- [Hosts](hosts.md)
- [Payments](payments.md)

Public product names are Hypermesh, Your Model, Full Model, host, renter, and
certified. The inference path in front of a host is the gateway. The services
behind catalog, lease, identity, and payments are the control plane.

## Licenses

Licenses live with the code. Spanopticon documents, templates, and its
generator are Apache-2.0. The host agent and the gateway publish their own
license files. This bundle does not restate those grants.
