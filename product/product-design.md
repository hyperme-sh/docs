# Hypermesh product design

Status: draft 0.8
Date: 2026-08-21
Owner: Fyber Labs
Home: [FyberLabs/hypermesh-docs](https://github.com/FyberLabs/hypermesh-docs)

`cchamilt/hypermesh` is the v0 marketing site. This repo is the product source of truth.

## How to read this

**Decided** means it was decided in this repo and has not been reversed.
**Proposed** means it showed up on hyperme.sh or in architecture sketches. Treat those as options, not commitments.
**Marketing-only** means placeholder copy. Product, legal, and investor material use this repo.
**Internal** means this repo only. [embodied-pivot.md](embodied-pivot.md) is internal.

## Two products (public)

Two public products stay distinct: P1 is a certified box; P2 is a loaded catalog model. A certified box with a random uncertified model is P1. A catalog model loaded and passing live tests is P2. The homepage sells P2.

**Product 1. Certified hardware lease.** Hosts put a certified machine on the network. Renters who already have weights lease the box and load their own model. This is the Vast.ai-shaped product, with certification as the difference. Capacity lives in [models.md](models.md).

**Product 2. Certified loaded-model lease.** We pin a model artifact, soak it on a certified hardware class, and renters get an endpoint that already has that model loaded. They do not bring a GGUF. This is a second product. It sits on product 1. It does not replace it.

Assumption, until we have paying renters who say otherwise: most people, and almost all agents, want to try or use a model. Product 2 is what the renter homepage sells. Product 1 is what hosts join, and what power users use when they do have a model.

## Vendor rule

NVIDIA-first, not NVIDIA-only. They are farthest along on productizing edge SKUs we can actually buy and soak (Seeed NX, AGX Orin, Thor). The cert is a SKU plus an image plus a soak. A non-NVIDIA board can join when it can pass purchase identity plus host certification. The site stays NVIDIA-first until a second vendor has a passing class.

## Thesis

Hypermesh is a DePIN for leasing compute. People and AI agents rent certified machines. In v0, hosts are paid in USD through Stripe Connect. USDC payouts are after v0.

The first job is inference on small models. The bet is that both demand and the machines themselves get bigger. Same pattern as GPU mining leases. You did not start with a datacenter. You started with cards people already had, paid them for useful work, and the iron got larger as the market did. We already have the next size in the lab: an early AGX Orin 64GB. We will also run an AGX Thor kit ourselves.

The trust problem is product 1. Anyone can list a GPU. The renter needs to believe the box will still do what it claimed next Tuesday. Hypermesh certifies hosts two ways.

1. Certify the purchase. Known hardware, known image, known factory or partner test.
2. Keep the cert alive with periodic performance tests.

A host that fails a test drops off the certified set until it passes again.

Product 2 adds a second trust problem: the renter needs to believe the model on that box is the file we named, at the speed we named. That is a pinned artifact plus a soak, not a vibe about quality.

## Problem

Renting someone else's GPU is cheap and unreliable. Vast.ai and RunPod work if you are a human watching a dashboard. They do not tell you the machine is the SKU it claims, or that it will still hit the same tokens/sec after the host backgrounded a game.

DePIN GPU networks (io.net, Aethir, Akash, Nosana) add tokens and supply. They still mostly trust self-reported specs and reputation.

Most people who want inference do not have a model file ready. They want to try Llama 8B or Whisper. Ollama and Groq already taught that motion. Product 2 is that motion on certified iron. Product 1 is for the smaller set who already have weights.

Mining already solved a version of the hardware problem. NiceHash paid for delivered hashrate, not for a sticker on a box. Inference is messier. Certification plus ongoing tests is how a hardware lease feels closer to a mining contract than a random VPS. A loaded-model lease is closer to buying an API than buying a VPS.

## Who uses it

**Hosts.** People or shops with machines they want to earn on. Day one this is a Seeed NX class for volume, plus AGX Orin 64GB for larger models. They care about payout, uptime rules, and not getting bricked by a renter. They join product 1. They may also offer product 2 if they keep a catalog model loaded and passing tests.

**Human renters, try/use (most).** They pick a catalog model, pay, get an endpoint. Product 2.

**Human renters, BYO (fewer).** They have a GGUF or an engine. They lease a certified box and load it. Product 1.

**AI renters.** Agents. Same split, but almost all of them are product 2. Wallet or API key, a model name, a result. If agents cannot rent a loaded model, product 2 does not exist.

## What a lease is

Product 1: a claim on a certified machine class for a time window or a unit of work. You bring the model. Priced on hourly reserved time.

Product 2: a claim on a certified loaded instance. Named model, named quant, named hardware class, already in memory or ready on disk. You bring prompts. Priced on tokens plus a minimum hourly while loaded.

| Mining lease | Product 1 | Product 2 |
|---|---|---|
| delivered hashrate | delivered compute on a certified class | delivered tokens from a pinned model |
| pool payout | crypto payout to the host | same host payout |
| hardware advertised | certified class | certified class plus pinned artifact |
| cheat the pool | cheat the hardware benchmark | swap the file or drop below the soak |

Each product has its own price list. Detail is in [payments.md](../public-bundle/payments.md).

## Hardware class

Certified classes stay separate. This is product 1.

**NX volume class (decided).** Seeed Super J4012, Orin NX 16GB. The host SKU and the Kickstarter class. Industrial is the later 24/7 chassis if Super-mode thermals force us. The reboot-prone test system stays in the lab.

**AGX large class.** NVIDIA AGX Orin 64GB (Dev Kit or module). We already have an early unit, about 260 TOPS on our bench. NVIDIA rates the class at 275 sparse INT8 TOPS and 64GB. Purchase identity is the NVIDIA identity, not a Seeed serial. Kickstarter, if we still do it, is Super J4012.

**Thor class (we run).** Seeed NVIDIA Jetson AGX Thor Developer Kit Bundle, T5000, 128GB, 2070 sparse FP4 TFLOPS. Specs and the embodied use are in [embodied-pivot.md](embodied-pivot.md). Lab kit we operate. TOPS and TFLOPS sit on [models.md](models.md).

Seeed is still waiting on us to start the Kickstarter. They now have stock and a better thermal design than the NX-class box we have been running. Kickstarter, if we still do it, is a Seeed-fulfillment Super J4012 bundle.

I could not find a shipped "new Industrial" revision beyond what is on seeedstudio.com as of 2026-08-21. Their wiki still says they are designing a new industrial unit because the current fanless Industrial J4011/J4012 cannot hold Super mode on JetPack 6.2. If Seeed told us a newer SKU in email, name it and this section updates.

Checked on seeedstudio.com, 2026-08-21:

| Series | SKU | Module | Claimed TOPS | Price | Stock |
|---|---|---|---|---|---|
| Super | [J4012](https://www.seeedstudio.com/reComputer-Super-J4012-p-6443.html) (114110314) | Orin NX 16GB | 157 Super MAXN | $1,502.99 | In stock (US, CN, DE) |
| Industrial | [J4012](https://www.seeedstudio.com/reComputer-Industrial-J4012-p-5684.html) (110110191) | Orin NX 16GB | 100 | $1,813.99 | In stock (US, CN, DE) |
| Robotics | [J4012](https://www.seeedstudio.com/reComputer-Robotics-J4012-p-6505.html) (114110310) | Orin NX 16GB | 157 | $1,649.00 | In stock |
| Thor bundle | [AGX Thor Dev Kit](https://www.seeedstudio.com/NVIDIAr-Jetson-AGX-Thortm-Developer-Kit-Bundle.html) (E26061802) | T5000 128GB | 2070 FP4 TFLOPS | $5,500.30 | Seeed listing; stock unconfirmed |

Industrial is fanless, DIN/wall mount, TPM connector, wider I/O. It is the 24/7 NX host chassis. It is also the one Seeed says cannot run stably at Super mode on JetPack 6.2. Super is the NX class we certify first. Enroll AGX and Super J4012: [host-enroll.md](host-enroll.md). Super flash: [seeed-host-process.md](seeed-host-process.md). Public page: https://hyperme.sh/hosts.

AGX Orin 32GB is a later class if hosts show up with one. Same family, different cert.

The reboot test system stays in the lab until it holds a multi-hour soak. Until then it stays off the certified set and off Kickstarter. The AGX Orin we already have is the first soak box that is allowed to count. Thor is the first kit we operate toward the embodied pivot.

## Models and clusters

Capacity and the product 2 catalog live in [models.md](models.md).

Product 1 capacity: NX can hold 8B-class Q4. AGX Orin can hold 32B Q4 as the job and 70B Q4 as the stretch. Thor is 128GB and a later soak. TOPS and TFLOPS sit on [models.md](models.md). 70B sits on AGX Orin or Thor. Super J4012 is 8B-class Q4.

Product 2 catalog: models we have pinned and soaked on a class. First catalog entries should be the Orin soaks (8B Q4 on NX, 32B and 70B Q4 on AGX Orin, plus Whisper and embeddings).

Cluster is still product 1 language. A replica set is N certified boxes of the same class. A sharded cluster is one model split across boxes. Prefer one AGX Orin for 70B over sharding NX boxes. Thor has 4x 25GbE, which is the first class where a shard is not a joke. A shard waits on a soak.

## Certification

### Product 1. Hardware

**Purchase / identity. Certify the purchase.** A machine enters certified if the sale or first image can be attested: known SKU, known host image, intake test, device identity (TPM when present). Vendor-agnostic. NVIDIA just has SKUs we can buy today.

For Super J4012, purchase identity is the Seeed serial plus our image plus a soak. That is the Kickstarter bundle.

For AGX Orin 64GB, purchase identity is the NVIDIA module or Dev Kit identity plus our image plus a soak. We can run that soak on the unit we already have.

For Thor, purchase identity is the T5000 / 945-14070-0080-000 identity plus our image plus a soak we run on the kit we operate.

**Host certification / bench runs. Stay certified by testing.** We define the suite. The host agent runs it. The control plane schedules it and records pass/fail. No host-quorum at launch. Periodic tests: pinned small-model inference, thermal headroom, network path, host image hash, uptime. A random reboot fails the cert. Failing suspends new leases. Current leases need a written drain / migrate / refund policy.

### Product 2. Model artifact and loaded instance

A **model cert** is a pinned artifact, not a quality award.

- Exact file (hash)
- Quant and format
- Runtime and JetPack pair (or the non-NVIDIA equivalent)
- Tokenizer / chat template if it matters
- Advertised context
- Hardware class it was soaked on
- Measured tokens/sec and RAM at that context

We certify that the file is the file we named. License and safety are a later gate if we need them to ship a catalog entry.

A **loaded-instance cert** is that artifact, on a product 1 machine, passing a live check: hash still matches, endpoint answers the pinned prompt set inside the soak envelope. If the host swaps the file or the box drops below the envelope, product 2 drops. The hardware cert can remain if host certification still passes.

A host can be product 1 only (empty certified box). Product 2 requires product 1 plus a catalog model that is actually loaded.

### What a cert covers

BYO weights stay on product 1 without a model cert. Quality and safety wait on a named eval on a catalog entry.

## Payments

Detail is in [payments.md](../public-bundle/payments.md), including the [host method policy](../public-bundle/payments.md#host-payout-methods). Short version:

- Lease payments: USD through Stripe in v0; Fyber Labs is merchant of record. The stablecoin payment method (USDC on Base) is after v0.
- Host payouts: when live payouts open, hosts earn USD payouts to their bank; USDC payouts are after v0. For v0, a USD Connect transfer after a green window creates the entitlement (`fiat_bank`) for Phase B and launch. The bank payout is weekly on the Connect schedule, with no minimum. USDC host payouts are after v0. AIL stays proposed.
- Card-to-USDC (post-v0): Stripe embedded onramp to the renter's bound wallet; Stripe is merchant of record for that purchase.
- Product 1 priced hourly. Product 2 priced per 1k tokens plus a loaded-hour minimum.
- Take: 12% hourly (P1 / Your Model) and 18% certified per-token (P2 / Full Model, including per-token under a P2 lease). Publish lock 2026-10-31. Gross-up on the pre-tax price. The v0 site's 1-2% is dead.
- First paid motion: product 2 on the AGX Orin we own.

## Phasing

**Phase 0.** Honest docs. This file. Quarantine placeholder site claims.

**Phase 1.** Soak the AGX Orin 64GB we own. Buy Super J4012 units from stock. First paid renter is a loaded catalog model on that AGX (product 2). Phase 1 runs without Kickstarter.

**Phase 2.** Product 2 catalog of a few pinned models. Replica sets, same class only. Kickstarter as a Seeed Super J4012 bundle if we still want the campaign. Thor kit in our lab, unlisted.

**Phase 3.** Still-larger machines and the embodied work in [embodied-pivot.md](embodied-pivot.md). Public bot rental only after a paid inference lease exists and we have done one embodied lease ourselves.

The site's plan to become the certification authority for Helium and io.net is a later business, not a launch plan.

## Stack

Control plane is Panopticon. Design: [panopticon-control-plane.md](panopticon-control-plane.md).

- Product service: `products/hypermesh/` on [FyberLabs/panopticon](https://github.com/FyberLabs/panopticon). Folder and package are `hypermesh` / `hypermesh_service`.
- Core already has Keycloak, users/orgs, ACL, Stripe payments (payment-service), API keys, and the `controlplane.events.v1` event envelope through per-service outboxes.
- Host agent (proposed Go) stays out of that repo. It enrolls, heartbeats, runs the host-certification suite, applies the tunnel.
- Tunnel: WireGuard or equivalent. Control plane allocates, agent applies.
- Lease pay: USD through Stripe, Fyber Labs merchant of record. Host payout: a USD Connect transfer after a green certification window creates the entitlement (`fiat_bank`). The bank payout is weekly on the Connect schedule, with no minimum. USDC host payouts are after v0. Record `payout.due` even if the transfer is later.
- Boring Postgres with `tenant_id` RLS. One Hypermesh marketplace tenant at launch. Hosts are organizations.

What I would keep for Phase 1: a host agent, the Hypermesh product service, WireGuard or an equivalent tunnel, Postgres, Stripe USD payments, Connect host payouts, soak the AGX Orin we have, two Super J4012 units, and one loaded catalog model on the AGX.

What I would defer: our own subnet, our own token, an IPFS-hosted dApp, SOC 2 claims, a custom chassis, Kickstarter as a blocker, sharded 70B marketing, a giant model catalog, public bot rental, self-custody deposit addresses and on-chain host payouts.

Avalanche HyperSDK, Chainlink, IPFS, Arweave, AIL: still proposed, not launch blockers.

## What the current site gets wrong

hyperme.sh is a v0.dev marketing page. Useful as a mood board. Dangerous as a source of truth.

Placeholder claims on the v0 site (product and investor material use this repo):

- Named team that is not us (Alex Chen, Sarah Rodriguez, Marcus Thompson, Dr. Lisa Wang)
- Community counts (25K members, 12K Discord, 3.2K GitHub stars)
- 2024 roadmap dates that have already passed
- SOC 2 as if we have it
- Grant and fund figures presented as ours ($15M infraBUIDL, $250M Avalanche9000, 400K Aethir GPUs)
- TOPS as a tokens/sec claim, or 70B next to an NX / Super J4012
- One product that is both "rent a GPU" and "try Llama" with no seam
- The embodied pivot, Thor as a public SKU, or "rent a robot"
- 1-2% platform fee, AIL distribution pies, year-3 revenue

Keep as proposed, labeled proposed:

- Certification licensing to other DePIN networks
- AIL / Avalanche as a later rail
- Go host client and WireGuard

## Decisions made this pass

1. NX cert class is Super J4012, not Industrial.
2. Payment (updated 2026-11-12): USD Stripe payments for leases; a USD Connect transfer after a green window creates the host entitlement (`fiat_bank`) for Phase B and launch. The bank payout is weekly on the Connect schedule, with no minimum. Fiat eligibility is US individuals, sole proprietors and companies in all 50 states, including NY and HI. USDC host payouts are after v0 and are not a Phase B blocker. Each enrollment stores one payout method/rule; the environment default affects new enrollments only. Renter USDC pay-in is after v0. No AIL at launch. Take is 12% hourly and 18% certified per-token. [payments.md](../public-bundle/payments.md#rails), [Phase B decision](phase-b-exit-evidence.md#fiat-payout-decision-and-implementation-sequence-2026-10-16).
3. Product 1 hourly. Product 2 tokens plus loaded-hour minimum.
4. We define and schedule tests. The host agent runs them. No quorum at launch.
5. First paid renter is product 2 on the AGX Orin we own.
6. Control plane is Panopticon `products/hypermesh`. One marketplace tenant. [panopticon-control-plane.md](panopticon-control-plane.md).

Overturn any of these in chat and this list updates.

## Next

Product, payment, and Panopticon mapping are good enough to build the product service against.

Still later (other files):

- An honest marketing site (real hardware, real soaks or "coming soon", no fake team or stats)

Still needed as docs:

- Certification spec for hardware and for loaded models
- Lease protocol (offer, accept, settle, dispute) at the wire level
- Host agent implementation (contract is in the Panopticon doc)
- Soak numbers from the AGX Orin we own

Until those exist, build against this file, [models.md](models.md), [payments.md](../public-bundle/payments.md), and [panopticon-control-plane.md](panopticon-control-plane.md).
