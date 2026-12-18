# Orchestrator v1: agent capacity placement

Updated 2026-12-17

Parent: [versioned-roadmap.md](../planning/versioned-roadmap.md), [Squad agent workers](squad-agent-workers.md), [Conductor remote-agent ingress](https://github.com/hyperme-sh/hypermesh-conductor/blob/main/docs/remote-agent-prompt-ingress.md).

## Relationship to older notes

Orchestrator v1 agent routing aligns with Plane as the sole Hypermesh database
owner ([v0+ design paper](v0-plus-design-paper.md)). Where older private notes
conflicted, this page and infra operating rules govern implementation.

- **Persistence.** Orchestrator calls Plane for leases and tickets and keeps
  no database of its own. This design does not migrate existing service data by
  itself.
- **Tickets.** Signing algorithms for placement tickets must stay upgradeable
  per infra cryptography rules. A fixed curve requirement is not part of this
  public design.
- **Distribution.** The v1 target replaces the moving TEST image with a
  version tag and `latest` on each default-branch merge. The image tag does
  not set the Python package version. This design grants no release authority.
  [FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md)
  governs manual release and promotion actions.

## Decisions

1. **Role.** In v1 the orchestrator is a **capacity picker** only. It chooses *where* a job may run; it does not own prompt routing, scheduling queues, pricing, deal hunting, or third-party hourly rentals.
2. **Entry point.** **Conductor** remains the **only** ingress for remote and cloud agents. It keeps running the agent via `POST /v1/remote-agent/prompt-submit`. For each job, Conductor asks the orchestrator for a placement, then executes on that target.
3. **Placement targets (v1).**
   - **(a) Hypermesh hosts:** headless Visor workers on host leases, reusing the existing AIuditor allowed-hosts check, Plane lease flow, and host tickets.
   - **(b) Hypermesh-operated cloud workers:** Azure Container Apps **Jobs**, not VMs. They must become more economical; cost and economics research is **deferred** (open).
   - **(c) Third-party agent providers** (Cursor cloud agents, OpenAI Codex, Anthropic, and similar) behind a **pluggable adapter**. Ship one adapter first; which provider is first is **TBD**.
4. **Billing.** v1 uses **customer-owned provider keys** passed through, as Conductor already does for chat. The orchestrator performs **no** metering or pricing in v1.
5. **Out of v1.** Pricing, deal hunting, third-party hourly rentals, and **scheduling** (future reservations, cron-style queues). Scheduling stays a **separate service**; tracking issues remain [orchestrator #23](https://github.com/hyperme-sh/hypermesh-orchestrator/issues/23) and [#24](https://github.com/hyperme-sh/hypermesh-orchestrator/issues/24) until a scheduler repository exists.

## Orchestrator service shape (v1)

| Property | Decision |
| --- | --- |
| Interface | Stateless **HTTP** service; the existing **CLI** and lease client remain. |
| API (minimal) | `POST /v1/placements` — job constraints in; chosen target plus any lease or ticket handles out. Standard health endpoints. |
| Visibility | **Internal only**; **Conductor** is the caller. |
| Persistence | **No database.** Plane owns the only Hypermesh database; every service uses Plane’s API for leases and tickets. |
| TEST deploy | Single TEST VM Compose via upstream addition to [hyperme-sh/spanopticon](https://github.com/hyperme-sh/spanopticon) stock `profiles/` and enterprise compose. |
| Production deploy | Azure Container Apps (stateless HTTP). |
| Release | The v1 publish workflow targets each default-branch merge, auto-tags `vMAJOR.MINOR.(N+1)` and publishes that tag plus `latest` through the infra-owned publish path. No `:test` image tags for this service. |
| Signing | Use the plane ticket issuer configured for the environment; algorithms are upgradeable. |

## Doc reconciliation

Older text implied the orchestrator owned host-market **pricing and timing**, v1 **scheduling** lived in the orchestrator process, or the public site promised **scheduled jobs** on orchestrator. This note supersedes those for v1 agent routing:

| Source | Was | v1 truth |
| --- | --- | --- |
| Older private orchestrator operations notes | Host-market pricing and timing | Capacity placement and lease/ticket preparation only |
| [versioned-roadmap.md](../planning/versioned-roadmap.md) (v1 table) | Orchestrator as a rule-set client with server-side price caps | Rule sets and price caps belong to the **scheduler** and Conductor policy; orchestrator v1 is placement-only |

## Vertical slices

1. **Orchestrator release fix** — prepare the authorized workflow to auto-tag `vMAJOR.MINOR.(N+1)`, publish `latest` without `:test`.
2. **Orchestrator HTTP placement API** — `POST /v1/placements` and health.
3. **Conductor calls orchestrator** — remote-agent jobs request placement before execution.
4. **ACA Jobs worker target** — Hypermesh-operated cloud worker as a Container Apps Job.
5. **First third-party adapter** — one provider behind the adapter interface (provider TBD).
6. **Spanopticon compose + infra prod ACA stack** — TEST compose upstream profile; production ACA service definition in infra.
7. **End-to-end TEST check** — submit via Conductor → orchestrator places → worker runs → result returns (registered in nightly batch; not run by hand on shared hosts).

## Open questions

- **ACA Job economics** — unit cost and scaling assumptions for Hypermesh-operated workers (research deferred).
- **First third-party adapter** — Cursor cloud vs Codex vs Anthropic (TBD).
- **Own-keys billing vs Hypermesh-operated workers** — who pays for ACA Job compute when the customer’s keys fund model calls only.
