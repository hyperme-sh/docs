# Vocabulary

Date: 2026-09-18
Updated: 2026-10-07
Author: Fyber Labs
Parent: [voice.md](voice.md), [public-sites.md](public-sites.md), [design-review-states.md](design-review-states.md)

Standing nouns and retired labels. Use these in this repo, PRs, and public/open-source docs. Not site copy.

Design/review states live in [design-review-states.md](design-review-states.md). Main sequence: **design approval, then final approval**.

## Hard constraints

**Not**, **Paused**, **Block**, and **Stop** are planning words. They belong in architecture and roadmaps, once, with the reason. Everywhere else, describe the current design.

Software is flexible. A hard rule here is not a physical law. Some things that look impossible get built anyway. Repeating bans throughout the docs makes later changes harder to rethink.

Paused and Out of scope as *review states* stay in [design-review-states.md](design-review-states.md). Public-copy gates stay in [voice.md](voice.md) and [public-sites.md](public-sites.md). The **Do not say** column below is vocabulary, not a product restriction.

## Standing nouns (internal)

These are the names for the grant plane.

| Say | Job | Do not say |
|---|---|---|
| **AIuditor** | Enterprise grant, approval, audit, contract, model and host certification program, and automated safety screening at its door. Branded product name that may be used publicly (decided 2026-10-10). Own roadmap: [aiuditor-roadmap-2026-10-10.md](aiuditor-roadmap-2026-10-10.md). Code: `products/aiuditor`, edge `/api/v1/aiuditor`. | Panopticon gateway. Not AImmune. Not the Hypermesh marketplace. Its console is not on hyperme.sh. Not `/api/v1/auditor`. |
| **AIuditor door** | Data plane: posture, chat proxy, automated safety screening, IR hold, receipts. Code: `products/hypermesh-gateway`, wire prefix `hm_gw_`. | Fyber router, Fyber gateway, `hm_rtr_` in new prose. |
| **Hypermesh** / **Hyperme.sh** | Public capacity market: P1 box, P2 loaded model, host cert, host payout. | Do not call the marketplace AIuditor. |
| **Panopticon** | Multi-product platform: SSO, tenancy, ACL, Stripe rails. | Not an AI product. Not the door. |
| **Site inbox** | Brewnix / AImmune incident tickets (`fyber.auditor` API, `/auditor/v0`). | Do not call this AIuditor. Folder rename can wait. |
| **AImmune** | On-box Brewnix harness. | Not AIuditor. |

`hm_gw_` stays the credential prefix until a deliberate rotate. `path_a*` and `path_b*` identifiers keep their names until the rename lands. The agreed names are in the next table.

## Host payout wording

**When live payouts open, hosts earn USD payouts to their bank through Stripe Connect. USDC payouts are after v0.** Use this fixed wording without branching on the environment
default. The only v0 method is USD to a bank; [payments](../public-bundle/payments.md)
records eligibility and later migration. A method description must not announce
live payouts before live transfers are enabled. Renter payment wording is separate.

## Host trust and networking (internal)

The old Path A / Path B labels named four unrelated pairs. Say what the thing does. The middle column shows today's code identifier and, after the arrow, the name it will be renamed to.

| Say | Job | Code today → agreed name | Do not say |
|---|---|---|---|
| **Hardware intake** | Purchase and identity evidence recorded when a host enrolls: SKU, vendor, module, fingerprint. | `path_a` → `hardware_intake`; `path_a_state` → `intake_state`; installer gate `path_a` → `intake` | Path A |
| **Certification** | Plane-side decision that a device may take leases. Its state is the certification state. | `path_b_state` → `cert_state`; `last_path_b_at` → `last_cert_at`; `hypermesh.cert.path_b.passed.v1` / `.failed.v1` → `hypermesh.cert.passed.v1` / `hypermesh.cert.failed.v1`; installer gate `path_b` → `certification`; bench `--path-b` → `--certification` | Path B |
| **Lab soak** | The certification job the host agent runs: the suite we defined, its soak window, and the scorecard it posts. A failed lab soak suspends the device. | job kind `path_b` → `lab_soak`; `path_b_suite_id` → `lab_soak_suite_id`; lease reason `path_b_failed` → `lab_soak_failed` | Path B soak |
| **Bench runs** | Portal-safe reads of lab soak results and scorecards. | `/path-b/runs` → `/bench-runs` | Path B reads |
| **Panopticon TURN allocate** | The plane mints short-lived TURN credentials and URIs (`POST /api/v1/turn/allocate`, `products/turn`). A standalone lab relay, if one ever runs, mints the same JSON. | — | TURN path A, path B interim |
| **Host WireGuard join** | The host dials out to the plane's WireGuard peer. No inbound port on the host. The **TURN relay** is the separate media relay on the same network. | host tunnel apply; door peer in `products/hypermesh-gateway` | Path B (networking), Path A (relay) |

Settlement units in [tokenomics](https://github.com/FyberLabs/panopticon/blob/main/docs/tokenomics.md) use their own plain names: native USDC (post-v0), Fyber-minted 1:1 token (parked), operator-local credits.

## Retired labels

**Panopticon gateway** — retired as a standing noun. Say **edge** (`controlplane-edge`) or **AIuditor door** (`hypermesh-gateway`). Those are two nouns.

**Path A / Path B** — retired as day-to-day / open-source / cross-repo nouns (same spirit as the review-state renames). Say the concrete cut instead: **hardware intake, host certification, lab soak, bench runs, lease, catalog, host enroll, Panopticon TURN allocate, host WireGuard join, test Stripe smoke**. New UI/docs copy uses these terms, not Path A or Path B. Where the label meant nothing beyond "the second attempt," drop it.

Public surfaces already ban Path A / Path B, and "lab soak" stays internal like "soak". Keep and strengthen that. [voice.md](voice.md), [public-sites.md](public-sites.md).

**Honest-meta** / "copy stays honest" — not a public noun. Author instruction only. Do not print "copy stays honest," "honest claims," or "honest copy" on a Fyber surface. Say the product state: soft opening, test plane, prices provisional. Do not narrate that we are being honest. Same public-page rule as Path B. [voice.md](voice.md), [public-sites.md](public-sites.md).

**Open item** (document only, not blocking): code/API identifiers `path_a*` / `path_b*` keep their names until the rename lands. Agreed names: [Host trust and networking](#host-trust-and-networking-internal).

“Not the original design” is not a standing brand.
