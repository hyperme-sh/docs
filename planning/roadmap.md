# Historical version story

The [v0/v1/v2 delivery roadmap](versioned-roadmap.md) is the current sequencing
authority. The numbered milestones below are the original product story, not a
current inventory or authorization to change package versions.

Status: draft 0.1
Date: 2026-08-21
Parent: [product-design.md](product-design.md)
Superseded for v0 sequencing: [roadmap-v0-2026-09-28.md](roadmap-v0-2026-09-28.md) (v0-2026-09-28) extends this file with v0 phases and self-contained work packages. This file keeps the version story; where they conflict, the v0 doc wins.

Work is done when its PR merges with green CI; integration tests run only in CI and the nightly batch. See [definition-of-done.md](definition-of-done.md).

Versions are what we ship. Phases in product-design are the story. Site dates and community counts wait on numbers we measured.

Clustering and sizing UI wait on a stable Fyber AGX Orin 64GB. We do not have a soak envelope yet.

## Now (0.1)

Control plane on Panopticon `main` (`products/hypermesh`, :8010). In-memory first paid motion: Checkout → active on seed AGX → `payout.due`. Host agent not in that repo.

Site: still v0 placeholder. Honest rewrite is assigned ([marketing-site.md](marketing-site.md)).

## 0.2 Host on the AGX

[host-agent.md](host-agent.md). JetPack/L4T image we actually run. Agent enrolls, heartbeats, stub cert suite, applies an allocated tunnel, runs one product 2 job in an NVIDIA-runtime container.

Done when the box we own does that against Panopticon, not when a README says it might.

## 0.3 First real soak + first real dollar

Pin a catalog hash. Measure envelope on the AGX (8B Q4 is the first in-tree id; 32B Q4 is the AGX *job* once it fits the soak). Host certification is a real suite, not a stub. A renter can Checkout and hit a live endpoint.

Lease take is 12% hourly (P1) and 18% certified per-token (P2), publish-locked 2026-10-31. Host payout uses a USD Connect transfer after a green window (`fiat_bank`, updated 2026-10-16); the bank payout is weekly on the Connect schedule, with no minimum. This early milestone may still record an owed share as `payout.due`. That due record is not a completed bank payout. USDC host payouts are after v0.

## 0.4 Honest site + Super J4012 in the lab

Site matches this repo. Buy Super J4012 units from stock. Soak NX class. A public tok/s number waits on *our* NX numbers.

Kickstarter page can be drafted ([kickstarter.md](kickstarter.md)). Campaign can wait.

## 1.0 Hosts besides us

The [verification service](design/verification-providers.md) is a candidate for v1
and the open source package. Keycloak and IPinfo Core decisions are retained;
Firebase PNV with SignalWire fallback is selected for phone control; Twilio remains an optional example. Delivery and deployment remain
separate qualification work, not a new v0 acceptance requirement.

Seeed-fulfillment Super J4012 (or our flash of the same SKU) can enroll as product 1. Product 2 catalog is a few pinned models we soaked. Persistence (not in-memory) on the control plane. A host receives the full settled payable through a USD Connect transfer and bank payout (`fiat_bank`), with provider payout observations and failure monitoring recorded under the [current payment policy](../public-bundle/payments.md#rails). USD is the only v0 payout method; USDC payouts are a post-v0 option for eligible hosts once Stripe enables that environment. Missing USDC payout preview access does not block the v0 launch. Live money movement still requires counsel.

Kickstarter may run here if Seeed is ready and the AGX image is cloneable.

## After 1.0 (stretch)

After the AGX test system is stable:

- Replica sets: N same-class boxes for concurrency (1GbE is enough)
- Model selection/sizing UI: which catalog ids fit NX vs AGX vs later classes
- Hardware classes later: discrete NVIDIA, DIY/eBay, leased cloud, then non-NVIDIA when pin-able. [hardware-classes.md](hardware-classes.md). Public classes wait on a stable AGX.
- Sharded one-model-across-boxes: needs 10GbE and a soak. Thor 25GbE is the first serious candidate and stays a lab kit
- Hosted payments in v0 are fiat only and use Stripe Connect only, with no Stripe Checkout: renters pay by credit card through Stripe Connect's card payment flow, and hosts receive Connect payouts ([Connect-only decision](decisions/2026-11-30-connect-only-payments.md)). The hosted network has no USDC, wallet, onramp or Base payout rail in v0. Hosted USDC is planned later work and needs its own design before code. The crypto SDK is a separate planned system ([2026-11-27 decisions](decisions/2026-11-27-v0-design-locks.md#1-payments-are-fiat-only), narrowed 2026-11-29).
- AIL / subnet: still proposed

## Later than a version

Public bot rental, Thor on the homepage, Industrial J4012 as the NX class, 70B next to a Super J4012, SOC 2, Helium/io.net cert authority, and year-3 revenue stay later files or later soaks.

Deferred, secondary: shared agent memory on existing SociACL notes behind Check, with ideas from gnosh; no code reuse, no token. [proposal-sociacl-memory-gnosh-2026-10-30.md](proposal-sociacl-memory-gnosh-2026-10-30.md).

Proposal, awaiting Product Greenlight: social discovery on s3r.ch and pooled access to Hypermesh capacity. Fyber holds no pooled funds and does not move money between people. [proposal-social-sharing-discovery-2026-11-05.md](proposal-social-sharing-discovery-2026-11-05.md).

Deferred, secondary: AGENTS.md for our own repos and separate public guides for integrators and deployers; Microsoft Scope watch-only. [proposal-agents-docs-and-scope-2026-10-26.md](proposal-agents-docs-and-scope-2026-10-26.md).

Deferred, secondary: SociACL across networks. Portable data-move grants checked by SociACL at the destination; attestations-only on-chain, no token. [proposal-sociacl-multi-network-2026-10-26.md](proposal-sociacl-multi-network-2026-10-26.md).

Deferred, secondary: Zenoh as an edge delivery bridge for small devices. Delivery only, never a second event bus, nothing touching payments, identity or keys. [proposal-zenoh-edge-bridge-2026-10-26.md](proposal-zenoh-edge-bridge-2026-10-26.md).

Deferred, secondary: celld for small stateless Workers-style jobs, starting with a test-plane freshness pilot. Nothing touching payments, identity or keys. [proposal-celld-workers-2026-10-18.md](proposal-celld-workers-2026-10-18.md).

Deferred, secondary: Scion agent orchestration as an alternative to Cursor agents, only if a trigger fires. [proposal-scion-agent-orchestration-2026-10-15.md](proposal-scion-agent-orchestration-2026-10-15.md).

## Active roadmaps (2026-11)

Product lock date 2026-11-05. Each roadmap is its own draft. Review is Greenlight, then Sign-off. The Compose and production files land in their own pull requests.

- [Spanopticon open source](spanopticon-oss-roadmap-2026-11-05.md)
- [Compose early test](compose-early-test-cleanup-roadmap-2026-11-05.md)
- [Production infra build-out](prod-infra-buildout-roadmap-2026-11-05.md). [Gap 9](prod-infra-buildout-roadmap-2026-11-05.md#gap-9-production-startup-identity-and-organization-fixtures) is the production startup fixture requirement ([Infra #882](https://github.com/FyberLabs/infra/issues/882)).
- [Staged production promotion and experiments](deployment/staged-prod-promotion.md) — until a green nightly batch exists, production promotion is automatic weekly, plus manual at any time; flags and A/B when traffic starts; canary and blue/green later for s3r.ch and the Spanopticon tenants.
- [Scheduler, batching, and future lease reservations](scheduler-future-leases-roadmap-2026-11-10.md). Parent tracking issue [#475](https://github.com/hyperme-sh/hypermesh-docs/issues/475).

## Site mapping

| Version | What hyperme.sh may say |
|---|---|
| 0.1–0.2 | Coming soon. Two products. Real SKUs. Numbers we measured |
| 0.3 | First catalog model, AGX, Checkout |
| 0.4 | NX class in the lab, KS "notify me" if we want it |
| 1.0 | Hosts can join, fees, catalog that is actually certified |
