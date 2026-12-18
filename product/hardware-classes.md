# Hardware classes

Status: draft 0.1
Date: 2026-08-23
Parent: [product-design.md](product-design.md)
Capacity tables: [models.md](models.md)
Scorecard: [host-scorecard.md](host-scorecard.md)
Host: [host-agent.md](host-agent.md)
Enroll: [host-enroll.md](host-enroll.md)
Seeed flash: [seeed-host-process.md](seeed-host-process.md)
Runtimes: [host-runtimes.md](host-runtimes.md)
Research addendum (internal): [hardware-classes-addendum.md](hardware-classes-addendum.md)
Host hardware roadmap (internal, **RESEARCH**, 2026-09 product review): [host-hardware-roadmap-2026-09.md](host-hardware-roadmap-2026-09.md). Scoring and Phase 1.5 candidates only. Publication is decided separately.

NVIDIA-first, not NVIDIA-only. One matrix. Every class is the same three objects: a SKU or instance type, an image we can pin, and a soak on the [scorecard](host-scorecard.md).

TOPS and TFLOPS sit on [models.md](models.md). This file is the class list.

A class is public when host certification has a pack for it. Public classes wait on a stable Fyber AGX.

## October 2026 contribution program

The [community hardware program](community-hardware-program-2026-10.md) supersedes
the older ownership and Jetson-first sequencing for test-channel intake. Lab and
volunteer systems start with Bronze validation once the site/services are live;
NVIDIA, AMD, Intel and AI accelerator candidates can contribute evidence without
Fyber owning the hardware. Certification and production eligibility remain
separate from individual signed test downloads.

## The matrix

| Phase | Class | SKU / identity | Image | Public |
|---|---|---|---|---|
| 1, when green | Fyber AGX Orin 64GB | owned NVIDIA module / Dev Kit | ours, pinned | first soak that may count; first paid Full Model |
| 1, when green | Seeed Super J4012 | 114110314, Orin NX 16GB | ours, pinned | volume / KS class; strong purchase identity |
| after AGX + J4012 enroll | other stock Seeed / Jetson | a buyable SKU we write a pack for | ours | only if we write the pack |
| after AGX + J4012 enroll | discrete NVIDIA known-BOM | named BOM, e.g. 4090, A6000, L40 | ours | named BOM, not a generic GPU |
| later | `diy-nvidia` | claimed parts, no attested BOM | ours | weak purchase identity; heavier host certification |
| later | eBay / secondary rack | photo + claimed SKU | ours | host certification and fail-to-suspend are the product |
| later | leased cloud | `cloud-<provider>-<type>` + region | ours if the provider lets us | host class; cert dies with the instance. Full Model public fallback is us buying an API |
| when pin-able | TPU / Trainium / Inferentia / AMD | hardware we or a host can hold, running our image | ours | a class when that pin exists |

Thor stays a lab kit ([embodied-pivot.md](embodied-pivot.md)).

## Now / Phase 1 (public when green)

**Fyber AGX Orin 64GB (owned).** First soak that may count. First paid Full Model.

**Seeed Super J4012 (Orin NX 16GB), SKU 114110314.** Volume / Kickstarter class. Strong purchase identity because we can buy the SKU. Enroll: [host-enroll.md](host-enroll.md). Flash: [seeed-host-process.md](seeed-host-process.md).

Later Linux UMA ranking, watch list, and AMD host certification / ROCm: [hardware-classes-addendum.md](hardware-classes-addendum.md). Research, 2026-08-31 / 2026-09-01, except the 7945HX cluster identity (decided). Phase 1 above is unchanged.

2026-09 Product-review expansion (SKU / memory / cost-watt, still **RESEARCH**): [host-hardware-roadmap-2026-09.md](host-hardware-roadmap-2026-09.md). That memo scores candidates. Public classes stay in this file.

## Next NVIDIA

After the AGX is stable and a J4012 image enrolls.

Other stock Seeed / NVIDIA Jetson SKUs we can buy and image (Nano Super, other NX) only if we write a pack. Prefer fewer SKUs.

Discrete NVIDIA we can pin: used or workstation cards (4090, A6000, L40) as a known-BOM class.

## DIY / homemade Blackwell

Later. Homemade Blackwell, or any DIY NVIDIA, is a class with weak purchase identity. Unknown cooler, PSU, board. Treat it as `diy-nvidia` until we have a named BOM we will attest.

Host certification is heavier: thermals, unexpected reboot, PCIe link width, driver/CUDA pin.

A Blackwell class is a named BOM + image + soak.

## eBay / secondary AI racks

Later. Same as DIY, worse. Mixed cards, unknown hours, unknown fabric.

Purchase identity is a photo + claimed SKU at best. Host certification and a fail-to-suspend rule are the product.

A multi-GPU rack implies on-box fabric and later cluster networking. Replicas can be N single-box leases first. Sharding waits on 10GbE/RDMA and a stable AGX era. Already stretch.

## Leased cloud as a host

Later. The "SKU" is instance type + region + our image, if the provider lets us run it.

Purchase identity is the cloud SKU, not a physical serial. Host certification is still ours. Isolation / noisy neighbor is a scorecard field. The receipt says `cloud-<provider>-<type>` so the renter can tell cloud from certified edge iron.

Full Model public fallback is us buying an API. This row is a host class: someone enrolls a rented A100/H100 as Your Model or certified Full Model capacity.

The cert expires with the instance. Preempt or reclaim is a fail.

## Non-NVIDIA when hostable

Google TPU / "tensor boards" and Amazon Trainium: a class when there is a public way to run our image and our soak on hardware we or a host can hold. Inferentia or Trainium cloud instances, if they ever look like a pin-able VM, join the leased-cloud row first.

AMD and others: same rule. NVIDIA-first because JetPack + container runtime is what we can ship now. 2026-08-31 research ranks Strix Halo as the next Linux UMA candidate if approved; it is a later class. The existing 4-node cluster is 4× 7945HX + 610M only (no dGPU). Lab/CPU workers. [hardware-classes-addendum.md](hardware-classes-addendum.md).

## Host software + network

[host-agent.md](host-agent.md) is Jetson-first today. It has to grow:

- Pluggable runtime per class: [host-runtimes.md](host-runtimes.md). Phase 1 is `cuda-jetson`. Discrete CUDA / cloud VM still only after Jetson enroll.
- Scorecard harvest on enroll and periodic host certification ([host-scorecard.md](host-scorecard.md))
- Image pin per class. One agent binary, many images
- Network: enroll, heartbeat, allocated tunnel now. Later, host NIC facts on the scorecard. 10GbE/RDMA when we open sharded clusters. Phase 1 stays ordinary Ethernet.
