# Sizing, priorities, and vertical slices

This page defines how Hypermesh scopes cross-repository work. Horizons describe
product increments; sizes describe engineering scope; priorities express
relative scheduling order within a horizon. None of these are delivery dates.

For the customer-facing capability list see [roadmap.md](roadmap.md). For
repository boundaries and merge order see
[delivery shapes](../architecture/delivery-shapes.md).

## Timing horizons

| Horizon | Meaning |
| --- | --- |
| **v0** | Finish core production deployment, USD payments, and service stability so a renter can pay for and use a certified model on real hardware. |
| **pre-v1** | Hardening, qualification, and policy work that must land before v1 features but is not part of the v0 launch bar. |
| **v1** | Scheduling, fleet policy, multi-agent workflows, and related control-plane depth once the foundation is live. |
| **post-v1** | Parked until user feedback or new services justify the investment. |

Horizons are product increments, not container tags or publication authority.
Standing deploy rules for Fyber engineering are in
[FyberLabs/infra `AGENTS.md`](https://github.com/FyberLabs/infra/blob/main/AGENTS.md).

## T-shirt sizes

Sizes describe engineering scope, including contracts, tests, and documentation.

| Size | Scope |
| --- | --- |
| **XS** | One documentation, configuration, or copy change in one owner with no contract change. |
| **S** | One bounded code change in one owner. |
| **M** | Several modules in one owner, or one adapter between two owners. |
| **L** | Several services, or one durable state machine with migrations and scenarios. |
| **XL** | A program that must split into smaller issues before implementation. |

Research spikes are sized separately from the feature they inform.

**Confidence** (when noted in design text): **high** when a contract and owner
exist; **medium** when one consequential design question remains; **low** when
feasibility depends on an experiment or external agreement.

## Priorities

| Priority | Typical use |
| --- | --- |
| **P0** | Blocks production correctness, release automation, or the v0 renter path. |
| **P1** | Required for v0 completeness or v1 foundations; not an immediate outage. |
| **P2** | Important quality, operator experience, or v1 depth after P0/P1. |
| **P3** | Parked, experimental, or optional product lines. |

Issue backlogs in owning repositories may prefix titles with horizon and size
(for example `v0 [M]:` or `P0:`). The [public roadmap](roadmap.md) stays at
capability level; detailed issues live in each owning repo.

## Vertical slices

A **vertical slice** delivers one user-visible capability end to end. Issues
within a slice are listed in **implementation order, data layer first**:

1. Shared schema, migrations, or Plane APIs (when shared state changes).
2. Service APIs, events, and outbox rows.
3. Domain behavior in owning services.
4. Interfaces (portal, gateway, Visor, CLI).
5. Contract tests and Spanopticon scenarios.

An issue belongs to the slice where it is first needed; later slices refer to
it instead of repeating it. A slice is done when contract tests pass and the
relevant Spanopticon integration lane is green on `main`.

## Mapping slices to delivery shapes

Use [feature shapes](../architecture/delivery-shapes.md#feature-shapes-to-delivery-shapes)
to choose repositories and which steps in the Contract-then-spec sequence apply.

| Slice theme | Feature shape | Typical sequence |
| --- | --- | --- |
| Lease checkout and meters | Payments / ledger | Plane contract → payment service → Spanopticon accounting scenario → docs |
| Host enrollment and certification | Host compatibility | Plane contract (if enrollment changes) → host → Spanopticon host scenario → docs |
| Catalog and runners | Models and runners | Plane catalog contract → host and images → Spanopticon catalog scenario → docs |
| s3r.ch and Squad workflows | Domain services | Infra bindings → Plane hooks (if needed) → Spanopticon cross-service scenario → service code → docs |
| Portal operator flows | Portal UI | Control APIs → portal UI → Spanopticon portal scenario → docs |
| Plane data-boundary migration | User data and identity + payments | Plane schema and data APIs → each consumer service → Spanopticon startup scenario → docs |

Skip steps that do not apply (for example, a host-only bugfix with no shared
state change does not need a Plane migration).