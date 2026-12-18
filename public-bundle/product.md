# How Hypermesh works

Hypermesh is a capacity market for inference. A host puts a machine on the
network. A renter leases that machine, or leases a model that is already
loaded on it. People and their API clients use the same products.

The trust problem is the machine and the file. A listing can claim any GPU and
any model. Hypermesh certifies the hardware class, keeps that certification
alive with scheduled checks, and, for a loaded model, pins the artifact and
rechecks that the live process still serves it.

## Two products

**Your Model.** You already have weights. You reserve time on a certified
hardware class and load your own file. The file is not model-certified. The
machine still has to pass hardware intake and host certification. Price is
reserved hours.

**Full Model.** You name a model. Hypermesh runs it. You send prompts. You do
not bring a weight file. Price on a certified route is per 1,000 tokens plus a
loaded-hour minimum while that instance stays loaded.

A certified machine with an uncertified model is Your Model. Full Model
requires a pinned artifact that is loaded and passing its live check. A host
can offer only Your Model. Full Model sits on a machine that is already
certified for Your Model.

Most API clients want Full Model: a model name, a key, and a completion. Your
Model is the path for a renter who already has weights, and it is the path
hosts join.

## Full Model routes

A Full Model request has an acceptable set that Hypermesh publishes for that
request. Hosts do not add substitutes. The renter pays the lowest price among
routes in that set that can run the request now.

1. **Certified Full Model.** A pinned artifact on a certification-green
   machine, passing a live instance check.
2. **Best price in the acceptable set.** When more than one certified machine,
   or a certified machine and a listed public API, can serve the request, the
   quote is the cheaper one that is actually available.
3. **Fallback.** No certified instance is green, or the certified price loses
   to a listed public API in the acceptable set. Hypermesh buys that run and
   remains the seller. The receipt names the route. Fallback is not certified
   Hypermesh hardware, and it does not create a host payout.

The promise is the cheapest route inside that live acceptable set. It is a
price among routes Hypermesh listed for the request.

If a certified request fails mid-flight, the unused remainder is refunded.
Hypermesh may finish the request on fallback at the same minimum price.

## Hardware classes

A class is a known machine, a pinned host image, and a host-certification
result for that pair. NVIDIA Jetson is the class family the installer
completes today:

| Class | Image |
|---|---|
| NVIDIA Jetson AGX Orin 64GB | JetPack 7.2.1 / L4T R39.2.1 |
| Seeed reComputer Super J4012 (Orin NX 16GB) | JetPack 6.2 / L4T 36.4.3, or JetPack 7.2.0 / L4T 39.2.0 |

Another board joins when it can pass hardware intake and host certification
on an image Hypermesh pins. The installer can fingerprint other hardware. It
enrolls and certifies the two classes above. Details and flash steps are in
the [host agent repository](https://github.com/hyperme-sh/hypermesh-host).

## Certification

**Hardware intake.** On enroll, the control plane records the class, the host
image, and the device identity. A trusted platform module is recorded when the
board has one.

**Host certification.** Hypermesh defines the checks. The host agent runs
them. The control plane schedules them and stores pass or fail. The minimum
check covers a pinned inference probe when a local completions endpoint is up,
thermal readings, the network path, the host image hash, and uptime. A reboot
since the last successful run fails the check. On the current agent, a
certification measurement expires after 24 hours.

A failed certification suspends new leases on that device. A failure during a
lease stops the work and settles the refund in [Payments](payments.md). There
is no vote among hosts.

**Model artifact.** A Full Model catalog row names the file hash, quant,
format, runtime, hardware class, advertised context, and the measured envelope
(tokens per second and memory at that context) from certification on that
class. The row certifies that the file is the file Hypermesh named.

**Loaded instance.** The same artifact on a certification-green device, still
matching the hash, answering the pinned prompt set inside the envelope. A file
swap or a drop below the envelope removes the Full Model route. Your Model can
remain if host certification still passes.

## Who calls what

| Caller | Path |
|---|---|
| Renter or API client, Full Model | Control plane for catalog and lease. Gateway for chat completions. |
| Renter, Your Model | Control plane for a certified class and a reserved window. The renter loads weights on that lease. |
| Host | Host agent to the control plane: enroll, heartbeat, jobs, tunnel. |
| Gateway | Service credential to the control plane for tickets, peers, and metrics. Renter traffic arrives as HTTPS. |

Chat completions stay on the gateway. The control plane grants the lease and
does not sit on the token path. See [Control plane API](control-plane.md) and
[Inference gateway](inference-gateway.md).

## Pricing concepts

Your Model is an hourly reservation of a certified class. Certified Full Model
is per 1,000 tokens plus a loaded-hour minimum. Fallback is tokens, at the
acceptable-set price, with no host payout.

The platform take is 12% of the pre-tax hourly price and 18% of the certified
per-token price, including per-token work under a Full Model lease. Take is
the platform share of the pre-tax price, applied by gross-up. The control
plane reads `HYPERMESH_TAKE_BPS_P1=1200` and `HYPERMESH_TAKE_BPS_P2=1800`.

For a host-side hourly reference `H_host`:

```text
hour_renter  = H_host / (1 - 0.12)            # lease price line
platform_fee = ((0.029 + 0.015 × s) × lease_price × (1 + tax_rate) + 0.30 + tax_fee)
               / (1 - 0.029 - 0.015 × s)      # separate line, per charge
```

Certified per-token quotes use `0.18` in that take term, then convert the
grossed-up hour into a per-1,000-token price from the certified throughput of
that artifact. The quote engine rounds up to integer cents. A printed
continuous formula is not itself a quote.

The lease price carries no processor term. Card processing, an allowance for
international cards (`s` is the share of non-US cards) and the Stripe Tax fee
(`tax_fee`, 50¢ where Hypermesh is registered) are in the separate platform fee
line, and sales tax is its own line. Stripe Connect's account and payout fees,
including the 0.25% payout term, come out of host earnings and are not in the
renter's price. Wherever a price is shown, the total with the platform fee is
shown too. Terms and sources are in
[fees](payments.md#fees). There
is no stablecoin payment method on the hosted network in v0.

A host minimum can be formed from measured loaded power and straight-line
depreciation of the box over three years, with the host's margin and demand
pricing above that minimum. This page does not publish class price tables.
The price a renter pays is the live catalog quote.
