# Hypermesh public docs

Public design, plans, and operator documentation for [Hypermesh](https://hyperme.sh).
Private market research and competitive analysis live in the private
`hyperme-sh/research` repository, not here. Implementation detail for each
service lives in that service's repository. The retired `hyperme-sh/hypermesh-docs`
repository is no longer authoritative.

**Operating rules** for Fyber engineering are maintained in
[FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md).
This repository describes product design and how to use Hypermesh; it is not
the rules home. If a design document disagrees with infra `AGENTS.md`, the rule
governs operation until both are aligned.

Each design choice is written once (usually in
[design/v0-plus-design-paper.md](design/v0-plus-design-paper.md)); other pages link
there instead of restating it.

## Start here

| Topic | Where |
| --- | --- |
| How Hypermesh works (products, certification, pricing concepts) | [public-bundle/product.md](public-bundle/product.md) |
| Control plane API, gateway, hosts, payments, deployment | [public-bundle/README.md](public-bundle/README.md) |
| Current design determinations and temporary v0 limits (not rules) | [design/v0-plus-design-paper.md](design/v0-plus-design-paper.md) |
| Delivery across Control, Plane, and Services | [architecture/delivery-shapes.md](architecture/delivery-shapes.md) |
| Production compute and edge shape | [architecture/production-compute-and-edge.md](architecture/production-compute-and-edge.md) |
| Architecture index | [architecture/README.md](architecture/README.md) |
| Service map and data flows (draft architecture) | [design/hypermesh-architecture-v0.md](design/hypermesh-architecture-v0.md) |
| Public feature roadmap (v0, pre-v1, v1, post-v1) | [planning/roadmap.md](planning/roadmap.md) |
| Sizing, priorities, and vertical slices | [planning/sizing-and-slices.md](planning/sizing-and-slices.md) |
| R&D and v1 design index | [design/rnd-backlog.md](design/rnd-backlog.md) |
| Product definitions (Your Model, Full Model) | product/ |

## Related repositories

| Repository | Role |
| --- | --- |
| [Spanopticon](https://github.com/hyperme-sh/spanopticon) | Plane templates and the manifest generator. |
| [FyberLabs/infra](https://github.com/FyberLabs/infra) | Infrastructure and operating rules. |
| Each Hypermesh service repository | Code, package version, and service README. |