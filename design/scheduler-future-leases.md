# Scheduler, batching, and future lease reservations

**Horizon:** v1 (sniping and long-horizon reservations are later work).

Conductor and Visor submit work to one **scheduler** service, which decides
*when* jobs run from rule sets and pricing. Renters can reserve host time in the
future, including when capacity is full now or when a later slot is cheaper. The
scheduler packs waiting jobs into reservations already held.

Hosts do not carry local cron policy; scheduling rules live in the scheduler.

## Service ownership

| Owner | Responsibility |
| --- | --- |
| Scheduler (incubated from [hyperme-sh/orchestrator](https://github.com/hyperme-sh/orchestrator)) | Shared queue, triggers, placement into time slots, batching into held reservations, rule evaluation including authorized auto-commit. |
| [hyperme-sh/conductor](https://github.com/hyperme-sh/conductor) | *What* runs: prompts, loops, workloads, and dependencies submitted to the scheduler. |
| [hyperme-sh/visor](https://github.com/hyperme-sh/visor) | Local or fleet placement by submitting work and constraints to the scheduler. |
| Orchestrator | Rule sets for how work may be scheduled and which cheaper contracts may be booked automatically. |
| [hyperme-sh/plane](https://github.com/hyperme-sh/plane) | Executes leases on hosts once a reservation reaches its start. |
| [hyperme-sh/marketplace-service](https://github.com/hyperme-sh/marketplace-service) | Commercial lease and entitlement records backing reservations. |
| [hyperme-sh/payment-service](https://github.com/hyperme-sh/payment-service) | Payment or authorization at booking; refunds under existing lease rules. |

The scheduler does not take payment, execute leases on hosts, or maintain a
second lease ledger. Plane does not decide *when* a reservation should exist.

## Queue, triggers, and rule sets

**Jobs** (prompts, loops, workloads) and **lease reservations** (future capacity
blocks) share one queue so the scheduler can pack jobs into held capacity.

Triggers include exact time, recurring schedules, flexible deadline windows,
and (in a later phase) event-driven starts such as capacity freeing or price
thresholds.

Rule sets carry price ceilings, start windows, priority, preemptibility, allowed
hosts and regions, and organization spend caps. **Auto-commit** books a
cheaper qualifying contract only when the rule set explicitly allows it and all
caps and approval thresholds pass.

## Future reservations and organization sharing

v1 reservations are up to one week ahead and at most one day of allocation per
booking. Payment or authorization runs through payment-service at booking; the
host commits the window.

Inside one organization, members may **share** remaining time on a held lease or
**release** unused allocation to another member. Share and release do not cross
organizations and do not move money between people.

## Phased delivery

| Phase | Deliverable |
| --- | --- |
| 1 | Scheduler service and unified job/reservation queue ([orchestrator#23](https://github.com/hyperme-sh/orchestrator/issues/23)) |
| 2 | Conductor, Visor, and orchestrator rule-set integration ([orchestrator#24](https://github.com/hyperme-sh/orchestrator/issues/24)) |
| 3 | Future reservations with payment authorization ([marketplace#3](https://github.com/hyperme-sh/marketplace-service/issues/3)) |
| 4 | Organization share and release ([marketplace#4](https://github.com/hyperme-sh/marketplace-service/issues/4)) |
| 5 | Event-driven triggers |
| 6 | Gated sniping (disabled until a separate market-stability review) |

## Related

- [Orchestrator v1 placement API](orchestrator-v1-agent-routing.md) — capacity
  selection distinct from calendar scheduling.
- [Payments](../public-bundle/payments.md) — booking, failure refunds, and USD policy.
- [Public roadmap](../planning/roadmap.md) — HM-021 and HM-030.