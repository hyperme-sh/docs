# Hypermesh public roadmap

This table lists customer-facing capabilities we are working toward. **v0** finishes core Azure production deployment, payments, and service stability so a renter can pay for and use a certified model on real hardware. **pre-v1** covers hardening and release automation that lands after the v0 bar but before v1 scheduling depth. **v1** adds scheduling, fleet policy, and multi-agent workflows once the foundation is live. **post-v1** items stay parked until user feedback or new services justify them.

Sizing, priorities, and vertical-slice conventions are in [sizing-and-slices.md](sizing-and-slices.md). Detailed discovery, acceptance tests, and issue status live in each **owning repository** (linked in the table) and in the design pages under `design/` and `public-bundle/`.

Horizons are product increments, not individual container tags. Standing deploy rules for Fyber engineering are in [FyberLabs/infra AGENTS.md](https://github.com/FyberLabs/infra/blob/main/AGENTS.md).

| Feature ID | Horizon | Feature | Status | Owning Repo | Link |
| --- | --- | --- | --- | --- | --- |
| HM-001 | v0 | Production owner HTTP services on internal Azure Container Apps with tag-based rollouts. | in-progress | FyberLabs/infra | [architecture/production-compute-and-edge.md](../architecture/production-compute-and-edge.md) |
| HM-002 | v0 | Unified edge scaling unit: HAProxy, coturn, and gateway behind Cloudflare for public HTTPS. | in-progress | FyberLabs/infra | [architecture/production-compute-and-edge.md](../architecture/production-compute-and-edge.md) |
| HM-003 | v0 | USD card lease checkout through Stripe Connect with idempotent payment commits. | in-progress | hyperme-sh/payment-service | [public-bundle/payments.md](../public-bundle/payments.md) |
| HM-004 | v0 | Per-service Postgres outbox and HTTP relay replace shared Kafka or Service Bus paths. | in-progress | hyperme-sh/controlplane-events | [design/hypermesh-architecture-v0.md](../design/hypermesh-architecture-v0.md) |
| HM-005 | v0 | Production startup fixtures: deterministic orgs, identity grants, and safe reset. | shipped | FyberLabs/infra | [public-bundle/deployment-scenarios.md](../public-bundle/deployment-scenarios.md) |
| HM-006 | v0 | Service channel image tags for deploys; bundles verified by tag with optional digest provenance. | in-progress | hyperme-sh/spanopticon | [design/v0-plus-design-paper.md](../design/v0-plus-design-paper.md) |
| HM-007 | v0 | s3r.ch sign-in: SEA identity, wallet login, and configured identity providers. | in-progress | FyberLabs/s3r.ch | [design/v0-plus-design-paper.md](../design/v0-plus-design-paper.md) · [Browser enrollment](../architecture/browser-sea-enrollment.md) |
| HM-008 | v0 | Host enrollment, heartbeat, certification suite, and WireGuard tunnel apply. | in-progress | hyperme-sh/host | [public-bundle/hosts.md](../public-bundle/hosts.md) |
| HM-009 | v0 | Paid inference through the gateway with lease tickets, safety policy, and usage reporting. | in-progress | hyperme-sh/gateway | [public-bundle/inference-gateway.md](../public-bundle/inference-gateway.md) |
| HM-010 | v0 | Plane lease lifecycle from offer through outcome and host payout entitlement. | in-progress | hyperme-sh/plane | [public-bundle/product.md](../public-bundle/product.md) |
| HM-011 | v0 | Self-hosted Spanopticon compute profile an independent operator can install. | in-progress | hyperme-sh/spanopticon | [public-bundle/deployment-scenarios.md](../public-bundle/deployment-scenarios.md) |
| HM-012 | v0 | Portal pay button, lease return flow, and operator-facing status. | in-progress | hyperme-sh/controlplane-portal | https://github.com/hyperme-sh/controlplane-portal/issues/240 |
| HM-013 | v0 | Sanitized host crash reporting with local consent; no raw uploads by default. | in-progress | hyperme-sh/host | [design/managed-telemetry-privacy.md](../design/managed-telemetry-privacy.md) |
| HM-014 | v0 | Catalog runner registry: approved runtime images per host class and model variant. | planned | hyperme-sh/plane | [design/catalog-runners.md](../design/catalog-runners.md) |
| HM-015 | v0 | Neutral accounting library and hosted payment adapter split for open-source consumers. | in-progress | hyperme-sh/controlplane-billing | [design/accounting-isolation.md](../design/accounting-isolation.md) |
| HM-016 | v0 | Cloudflare-only HTTP origins for Fyber production apps behind the edge unit. | in-progress | FyberLabs/infra | [architecture/production-compute-and-edge.md](../architecture/production-compute-and-edge.md) |
| HM-017 | v0 | Contact verification and onboarding risk checks toward Plane-backed SQL (design D22). | in-progress | hyperme-sh/verification | [design/v0-plus-design-paper.md](../design/v0-plus-design-paper.md#d22-verification-persistence) |
| HM-018 | v0 | Spanopticon scheduled TEST integration ([startup isolation](../architecture/startup-consumers.md)); no manual shared-host reruns. | in-progress | hyperme-sh/spanopticon | [design/v0-plus-design-paper.md](../design/v0-plus-design-paper.md) |
| HM-019 | v0 | Full Model and Your Model certification on AGX and NX classes we have soaked. | planned | hyperme-sh/plane | [product/full-model.md](../product/full-model.md) |
| HM-020 | v0 | Honest marketing site aligned to measured hardware and catalog claims. | planned | hyperme-sh/docs | [product/product-design.md](../product/product-design.md) |
| HM-021 | v1 | Durable scheduler queue with exact-time and recurring reservation windows. | planned | hyperme-sh/orchestrator | [design/scheduler-future-leases.md](../design/scheduler-future-leases.md) |
| HM-022 | v1 | Orchestrator v1 placement API for remote agents on hosts or cloud workers. | planned | hyperme-sh/orchestrator | [design/orchestrator-v1-agent-routing.md](../design/orchestrator-v1-agent-routing.md) |
| HM-023 | v1 | Squad-owned multi-agent task handoffs and shared leases on user keys. | planned | hyperme-sh/conductor | [design/squad-agent-workers.md](../design/squad-agent-workers.md) |
| HM-024 | v1 | Multi-plane peer grants so renters can lease hosts on another plane. | planned | hyperme-sh/plane | https://github.com/hyperme-sh/plane/issues/1 |
| HM-025 | v1 | Fleet class and network policies for Jetson, Strix Halo, and Mac hosts. | planned | hyperme-sh/host | [product/hardware-classes.md](../product/hardware-classes.md) |
| HM-026 | v1 | Direct external inference using organization credentials and provider billing. | parked | hyperme-sh/conductor | — |
| HM-027 | v1 | Visor companion nest with isolated desktops for up to four agents. | planned | hyperme-sh/visor | [design/rnd-backlog.md](../design/rnd-backlog.md#visor-companion-nest) |
| HM-028 | pre-v1 | Production canary and blue-green rollouts with automatic rollback signals. | parked | FyberLabs/infra | [design/v0-plus-design-paper.md](../design/v0-plus-design-paper.md#t5-canary-and-bluegreen) |
| HM-029 | v1 | Settlement meters and prepaid allocation tied to signed lease contracts. | in-progress | hyperme-sh/payment-service | [design/rnd-backlog.md](../design/rnd-backlog.md) |
| HM-030 | v1 | Rule-set clients for Conductor and Visor with server-side spend caps. | planned | hyperme-sh/conductor | [design/orchestrator-v1-agent-routing.md](../design/orchestrator-v1-agent-routing.md) |
| HM-031 | post-v1 | Stablecoin renter pay-in and on-ramp after USD v0 is stable. | parked | hyperme-sh/payment-service | [design/payments-connect-fiat.md](../design/payments-connect-fiat.md) |
| HM-032 | post-v1 | USDC host payouts where Stripe enables the payout environment. | parked | hyperme-sh/payment-service | [public-bundle/payments.md](../public-bundle/payments.md) |
| HM-033 | post-v1 | Public bot rental after paid inference leases are proven in production. | parked | hyperme-sh/docs | [product/product-design.md](../product/product-design.md) |
| HM-034 | post-v1 | Social discovery on s3r.ch without pooled wallets between users. | parked | FyberLabs/s3r.ch | — |
| HM-035 | post-v1 | Multi-host clustering and sharded large models after 10GbE soak evidence. | parked | hyperme-sh/plane | [product/hardware-classes.md](../product/hardware-classes.md) |
| HM-036 | post-v1 | SOC 2 program and third-party network certification licensing. | parked | hyperme-sh/docs | — |
| HM-037 | post-v1 | AIL or subnet token rail as an optional payment path. | parked | hyperme-sh/docs | [product/product-design.md](../product/product-design.md) |
| HM-038 | post-v1 | Embodied hardware leases and robotics pivot beyond inference-only v0. | parked | hyperme-sh/docs | — |
| HM-039 | post-v1 | Model sizing UI that recommends catalog models per host class. | parked | hyperme-sh/plane | — |
| HM-040 | post-v1 | Kickstarter or Seeed fulfillment bundles after cloneable AGX images exist. | parked | hyperme-sh/docs | — |
| HM-041 | v0 | Plane data-boundary consolidation: shared service persistence behind Plane APIs and migrations. | in-progress | hyperme-sh/plane | [architecture/delivery-shapes.md](../architecture/delivery-shapes.md) · [Operator directory](../architecture/operator-directory.md) · [Host payout history](../architecture/payment-payouts.md) · [Organization membership](../architecture/organization-memberships.md) |
| HM-042 | v0 | Automated release tagging and semver container promotion across service repositories. | in-progress | FyberLabs/infra | https://github.com/FyberLabs/infra/issues/4997 |
| HM-043 | v0 | Trusted model packaging and supervised local inference runtimes for catalog pulls. | planned | hyperme-sh/host | [design/rnd-backlog.md](../design/rnd-backlog.md) |
| HM-044 | pre-v1 | Signed network genesis, delegated network keys, and mutual tenant peering across Spanopticon, Plane, and browser-only s3r.ch networks. | planned | FyberLabs/SociACL | [design/network-genesis-and-peering.md](../design/network-genesis-and-peering.md) |
| HM-045 | pre-v1 | Model-assisted AIuditor request review: tunable heuristics, harness flags, shared ai-service inference, and Conductor contract updates. | planned | hyperme-sh/aiuditor | [design/aiuditor-content-review.md](../design/aiuditor-content-review.md) |
| HM-046 | pre-v1 | Shared ai-service platform inference: AIuditor review API first, then decision classes for other platform callers. | in-progress | hyperme-sh/ai-service | [design/ai-service.md](../design/ai-service.md) |