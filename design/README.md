# Design notes

Cross-service design intent for Hypermesh. These pages describe intended
behavior and boundaries; operating rules live in
[FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md).

| Document | Topic |
| --- | --- |
| [v0-plus-design-paper.md](v0-plus-design-paper.md) | Current determinations and temporary v0 limits |
| [hypermesh-architecture-v0.md](hypermesh-architecture-v0.md) | Service map and data flows (draft) |
| [hypermesh-isolation-plane-and-azure-edge.md](hypermesh-isolation-plane-and-azure-edge.md) | Database and data-plane isolation, Plane dependencies, and production edge topology |
| [delivery shapes](../architecture/delivery-shapes.md) | Control, Plane, Services, and merge order |
| [orchestrator-v1-agent-routing.md](orchestrator-v1-agent-routing.md) | Orchestrator v1 placement API |
| [scheduler-future-leases.md](scheduler-future-leases.md) | Scheduler queue and future reservations (v1) |
| [squad-agent-workers.md](squad-agent-workers.md) | Multi-agent handoffs on user keys |
| [conversation-api-contract.md](conversation-api-contract.md) | v0 Squad and forum messages API and MCP tools |
| [catalog-runners.md](catalog-runners.md) | Runner registry per host class |
| [accounting-isolation.md](accounting-isolation.md) | Neutral accounting library split |
| [managed-telemetry-privacy.md](managed-telemetry-privacy.md) | Crash reporting and consent |
| [payments-connect-fiat.md](payments-connect-fiat.md) | Connect-only fiat payments policy |
| [aiuditor-content-review.md](aiuditor-content-review.md) | Model-assisted request review, heuristics, flags, and ai-service usage |
| [ai-service.md](ai-service.md) | Shared platform inference API (reviews and later decision classes) |
| [rnd-backlog.md](rnd-backlog.md) | R&D themes and v1 design summaries |
| [network-genesis-and-peering.md](network-genesis-and-peering.md) | Signed network genesis and mutual tenant peering (pre-v1) |

Implementation status and acceptance tests are tracked in each owning service
repository and on the [public roadmap](../planning/roadmap.md).