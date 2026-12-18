# Hypermesh public docs

Public design and operator documentation for [Hypermesh](https://hyperme.sh).

This repository is the public home for product architecture, the v0+ design
paper, operator guides, and planning roadmaps. It inherits curated material
from the private [hypermesh-docs](https://github.com/hyperme-sh/hypermesh-docs)
source tree and will be revised for outside readers over time.

**Standing operating rules for Fyber engineering and agents are not maintained
here.** They live in
[FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md)
(see also [infra#5164](https://github.com/FyberLabs/infra/pull/5164)). If a
design document disagrees with an infra rule, the rule governs operation until
both are aligned.

## Start here

| Topic | Where |
| --- | --- |
| How Hypermesh works (products, certification, pricing concepts) | [public-bundle/product.md](public-bundle/product.md) |
| Control plane API, gateway, hosts, payments, deployment | [public-bundle/README.md](public-bundle/README.md) |
| Current design determinations and temporary v0 limits (not rules) | [design/v0-plus-design-paper.md](design/v0-plus-design-paper.md) |
| Production compute and edge shape | [architecture/production-compute-and-edge.md](architecture/production-compute-and-edge.md) |
| Service map and data flows (draft architecture) | [design/hypermesh-architecture-v0.md](design/hypermesh-architecture-v0.md) |
| Delivery roadmaps and version story | [planning/README.md](planning/README.md) |
| Product definitions (Your Model, Full Model) | [product/](product/) |
| Public voice and vocabulary | [style/](style/) |

## Three homes

| Home | Role |
| --- | --- |
| **This repository** | Public design, roadmaps, and operator narrative. |
| [Spanopticon](https://github.com/hyperme-sh/spanopticon) | Plane templates and the manifest generator. |
| Each service repository | Code, package version, and service README. |

Infrastructure and fixture setup are documented in
[FyberLabs/infra](https://github.com/FyberLabs/infra).

## What is not in this repository

Competitive analysis, private research, investor material, counsel questions,
private operations runbooks, credentials, and advisory or GHSA detail stay in
separate private repositories. They are intentionally excluded from this
public tree.