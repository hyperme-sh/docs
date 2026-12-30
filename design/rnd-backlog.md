# R&D and v1 design backlog (public summary)

This page captures durable architectural intent from active design work that is
not yet reflected as shipped product. It is a reader index: detailed issues and
acceptance tests live in owning repositories.

## Multi-plane and contracts

| Theme | Intent | Owners |
| --- | --- | --- |
| Multi-plane association and external leasing | Portable associations between planes so renters can use hosts on another plane with explicit grants. | [plane](https://github.com/hyperme-sh/plane), [host](https://github.com/hyperme-sh/host) |
| Portable signed contract and handoff | Signed lease or entitlement handoff between planes without duplicating ledger state. | Plane, [contract-authority](https://github.com/hyperme-sh/contract-authority), [aiuditor](https://github.com/hyperme-sh/aiuditor) |

See roadmap HM-024 and [planes](../public-bundle/planes.md).

## Fleet, hosts, and capability

| Theme | Intent | Owners |
| --- | --- | --- |
| [Fleet management](#fleet-management-by-class) | Class × runtime × network matrix; enrollment, drain, update, and removal without silent runtime substitution. | host, orchestrator, conductor, infra fixtures |
| Capability hosts | Hosts that advertise explicit capability profiles instead of generic enrollment only. | host, plane |
| Host runtime supervision | Host supervises pluggable local inference runtimes with policy v0 and implementation v1+. | host, conductor, bench |
| Trusted model packaging | Catalog and host pull paths verify signed, pinned model packages before execution. | host, plane catalog, bench |

Roadmap: HM-008, HM-014, HM-019, HM-025, HM-043.

### Fleet management by class

Runtime choices depend on hardware class (Jetson, Strix Halo, Mac, Linux NVIDIA,
managed clusters, and explicit experimental clusters). A failed or unavailable
profile is not silently replaced. Listeners require authenticated service calls;
loopback or proxy headers alone do not grant admin authority. Enrollment,
drain, update, and removal are idempotent operator and owner verbs; only
authenticated humans set pause or retire. Orchestrator places only within
allowed class and network profiles; Conductor surfaces explicit fallbacks.

## Visor and agents

| Theme | Intent | Owners |
| --- | --- | --- |
| [Visor companion nest](#visor-companion-nest) | Up to four managed companions per machine with isolated execution modes and nest UX; Squad membership stays SociACL-controlled. | visor |
| Visor development integration | Editors, project work, and external coding dispatch into Squad workflows. | visor, [s3r.ch](https://github.com/FyberLabs/s3r.ch), conductor |
| Live-run monitor | Operator view of active agent runs with consent and spend visibility. | visor |
| Usage budgets and tool permissions | Flightdeck-style budgets, tool allowlists, and audit logs for conductor-driven agents. | conductor, aiuditor |
| Model-assisted side-effect checks | Optional intention and side-effect review before destructive tools run. | conductor, aiuditor |
| [Content review with heuristics and flags](#content-review-with-heuristics-and-flags) | Tunable heuristic filter, model-assisted classification through ai-service, and harness-visible flags for Conductor requests. | aiuditor, ai-service, conductor |
| Identity-aware AIuditor routing | Per-organization policy profiles for automated checks. | aiuditor |
| Planner / worker split | Frontier planner with cheaper or local child agents for bounded subtasks. | conductor |

Roadmap: HM-023, HM-027, HM-030, HM-045, HM-046.

### Content review with heuristics and flags

AIuditor keeps deterministic access and routing checks, adds a versioned heuristic
pack with operator-tunable sensitivity, and escalates matches to a full reviewer
through shared ai-service. Verdicts can include harness-visible flags; only CSAM,
confirmed malware aimed at others, and confirmed credible self-harm block by
default. Conductor accepts flags, lengthens timeouts, and performs one model
review per request body while re-running policy on each hop. See
[aiuditor-content-review.md](aiuditor-content-review.md) and [ai-service.md](ai-service.md).

### Visor companion nest

Visor ships a small number of **companions** per machine (default one, up to four)
with distinct identity and scope. A plus control adds companions; stopping
removes execution authority. Containerized desktops are an alternative when
local desktop sharing is not workable. Minimized companions collapse into a
**nest** entry point for the squad forum. Die, resurrect, clone, and saved
companion sets are product goals beyond the first companion state machine
(landed in visor). Full isolated-desktop nest UX remains v1 work.

## Scheduling and orchestration

| Theme | Intent | Owners |
| --- | --- | --- |
| Scheduler queue and reservations | Shared job and reservation queue; future lease booking; organization share inside one org. | orchestrator (incubating scheduler), marketplace-service, payment-service |

See [scheduler-future-leases.md](scheduler-future-leases.md) and HM-021.

## Payments and marketplace

| Theme | Intent | Owners |
| --- | --- | --- |
| Settlement meters | Digest-meter readings through `record_usage`; settle only meters named in lease terms. | payment-service, plane, gateway |
| External sellers | Seller pools and reliability scoring distinct from Hypermesh class qualification. | marketplace, host |
| Trusted runtime metering | Signed usage aligned with lease contracts for activation qualification. | payment-service, infra qualification |
| Stripe USD prepaid allowance | Prepaid inference allowance for routed calls (v1+). | payment-service, conductor |
| Public try path | Limited catalog chat without a paid lease (policy v0). | gateway, plane |
| HTTP 402 machine payments (x402) | Research-only evaluation of machine-to-machine payment headers. | research |

Roadmap: HM-003, HM-029, HM-031 (parked stablecoin paths).

## Operations and platform

| Theme | Intent | Owners |
| --- | --- | --- |
| Fleet health and crash intake | Sanitized crash paths plus operator intake for fleet diagnostics. | host, visor, portal, infra |
| v0 design drift cleanup | Align services with Plane-owned data boundary and documented v0 contracts. | plane, gateway, identity services, portal |
| Brewnix model-host network | Optional turnkey safe model-host stack for lab and seller hosts (separate product line). | Brewnix repos, host |
| CRM and support automation | Connect support mail and skills into portal-facing operator tools (internal dogfood). | conductor, portal, infra |

Roadmap: HM-013, HM-041, HM-042.

## Plane data boundary

[Plane](https://github.com/hyperme-sh/plane) owns the only Hypermesh database,
all schema and migrations, and HTTP data APIs for auth, user, ACL, storage, and
payment services. Consumer services stop opening Postgres directly. This
unblocks consistent leases, identity, and settlement behavior.

Roadmap: HM-010, HM-041. Architecture: [delivery shapes](../architecture/delivery-shapes.md).