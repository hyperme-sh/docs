# Catalog runners

Status: proposed.
Date: 2026-11-29
Related: [hardware classes](../product/hardware-classes.md),
[product overview](../public-bundle/product.md),
[hosts](../public-bundle/hosts.md),
[production compute and edge](../architecture/production-compute-and-edge.md),
[v0+ design paper](v0-plus-design-paper.md)
Code: `hyperme-sh/plane` (`products/hypermesh/src/hypermesh_service`)

Plane holds a large model catalog. Each model can run on a set of host
classes. Whether a model fits a host depends on memory and on the software
that serves it: llama.cpp on CUDA, llama.cpp on Vulkan, vLLM, and so on. This
page makes that software a first-class catalog entity, the **runner**.

In this page "runner" means a model-serving runtime. It is unrelated to CI
runners.

## Why

Today every catalog row, private runtime profile and bench job carries its own
runtime image reference (`repository:tag`) in `image_ref`, for example
`ghcr.io/hyperme-sh/llama-runtime:test`. The same row also carries a
`runtime` string (`nvidia`, `llama-cpp-vulkan`) and, on private profiles, a
`backend` (`cuda-jetson`). The approved-image check
(`runtime_images.runtime_image`) runs against every row, using a seeded
repository plus the `HYPERMESH_RUNTIME_IMAGE_REPOSITORIES` list. Most rows
share one image, so the image, the backend and the approval are repeated per
row and drift independently.

## Entities

All of these live in Plane's existing PostgreSQL database. No new service or
store.

**Runner**

| Field | Meaning |
|---|---|
| `id` | Stable slug, for example `llama-cpp-cuda-jetson`, `llama-cpp-vulkan`. |
| `engine` | Serving engine, for example `llama.cpp`, `vllm`. |
| `backend` | The `lease_start` backend the host runs it under, from the backend table: `cuda-jetson`, `llama-cpp-vulkan`, `hip-rocm`, `llama-cpp-cpu`. |
| `loader` | `oci` or `gguf` for container or GGUF artifacts. |
| `status` | `experimental` or `approved`. |
| `owner_tenant_id` | Empty for network runners. Set for a renter-supplied runner, which only that renter's private models can use. |

**Runner version.** A runner has several versions at once, some approved and
some under test. Each version has a `version`, a `channel` tag (for example
`test`, `latest`, or a version or minor tag) and a `status` (`testing` or
`approved`). Builds differ by hardware, so a version maps each host class it
supports to its own image reference, `repository:tag`. AGX and NX can have
separate builds of the same runner version.

Runner versions use semantic versions and are patch-compatible within a minor
line: `1.4.0` through `1.4.x` serve the same models the same way. A breaking
change needs a new minor version.

Images can come from any registry. `ghcr.io/hyperme-sh/llama-runtime` and
an outside image such as `ghcr.io/ggml-org/llama.cpp:server-vulkan` are both
valid runner images. Deployments select explicit tags; a recorded digest is
provenance only. Images that `hyperme-sh` publishes follow each repository's
release and promotion policy.

**Host class** (existing `hypermesh_hardware_classes`, extended)

Keeps `id`, vendor, SKU, module and `memory_gb`. Adds `accelerator` (for
example `orin-gpu-sm87`, `gfx1151`). The classes a runner supports come from
its versions' per-class images.

**Model variant** (the `hypermesh_catalog` row)

One model artifact: `file_hash`, quant, format, advertised context and size.
Instead of one class and one image, it lists the runners that can serve it and
the memory each needs. Memory is per runner because engines differ in overhead
and KV layout. The model card may declare `memory_bytes` per runner. A bench
run stores a measured value per host class, runner minor line and variant, the
same scope as certification. The **effective memory** for a host class and
runner version is the measured value for that scope when one exists, and the
declared per-runner value otherwise. Prices stay on the row.

## Registry

Plane manages the runner registry through a new operator UI and API in Plane.
Operators add runners and versions and move them between statuses; renters add
their own runners for private models through the same API. Plane is permissive
about what it records. An `experimental` runner, or a `testing` version, can be
tried on hosts for bench runs and private models. Public listing and Full
Model sales need an `approved` runner and an `approved` version.

Every runner container runs inside the host workload jail described in
[hosts](../public-bundle/hosts.md). The host also starts it with hard
limits: memory capped at the effective memory for that class and runner
version, within the class headroom, plus caps on PIDs, CPU, writable storage and image
pull size. Plane does not accept a renter-supplied runner for a host class
until that class's hosts enforce these limits.

## Fit

A model variant fits a host class when both are true:

1. A runner version that the variant lists has an image for that class.
2. For that runner version, the effective memory fits the class memory under
   capacity rules in [How Hypermesh works](../public-bundle/product.md#hardware-classes).

Fit decides where a model can be tried. It does not by itself make a host
sellable for that model.

## Certification and selection

A certified pair becomes a triple: host class, runner minor line (for example
`1.4.x`), model variant. Bench and compact-cert jobs record the runner version
they ran, and the scorecard, `environment_hash` and sustained flag attach to
the triple for that version's minor line. A pass on one class or runner says
nothing about another, even when they share a runner.

Patch releases within a certified minor line stay certified with no new bench
run. A new minor version needs a new bench run. The host records the digest it
resolved at bench time and at `lease_start` only to show what actually ran. A
digest mismatch never decertifies a triple and never blocks a lease.

The renter host list keeps its current rule (`list_renter_host_devices`): list
selling hosts with a fresh heartbeat, no hold and no live lease that can fit
the model even if it is not loaded, and sort hosts already loaded GREEN with
that model first. For certified Full Model capacity, a host is listed only when
its class, the minor line of an approved runner version and the variant form a
certified triple and fit holds for that runner version. The lease runs on that runner version.
`catalog_is_public` requires at least one such triple, replacing the per-row
image check. The disk and model-cache checks stay as they are.

## Private models

A private model admission names a runner id: a network runner or the renter's
own. Runtime profiles (`HYPERMESH_MODEL_RUNTIME_PROFILES`) carry `runner_id`,
`class_id`, architectures and configuration; `backend`, `runtime` and the image
come from the runner version for that class. Plane rejects an admission whose
runner is unknown, belongs to another tenant, or has no image for the target
class. The AIuditor and host grant payloads keep their field names and carry
the resolved image reference.

## Enforcement

Plane validates at catalog import, private-model submission and bench job
creation: the runner and version exist, the tag is explicit, and the version
has an image for the class. Hosts get their approved runner list for their
class from Plane, not from a local allowlist. A host refuses any image that
Plane has not approved for it.

## What is removed

No compatibility layer and no data migration; this is pre-v1, so existing
rows are reseeded.

- `image_ref` and `runtime` on catalog rows, private runtime profiles and
  bench jobs. `backend` and `runtime` on runtime profiles.
- `normalize_runtime_image` and the `runtime_image` alias field.
- `HYPERMESH_RUNTIME_IMAGE_REPOSITORIES` in Plane and on hosts, and the
  hard-coded seeded repository in `runtime_images.py`. The runner registry
  replaces them.
- `oci_repo_digest` acceptance of `repo@sha256` references as runtime
  selectors.
- The single `class_id` on a catalog row, replaced by fit and certified
  triples.

## Jetson benchmark channel

For NVIDIA benchmarks on `ghcr.io/hyperme-sh/llama-runtime:latest`, Plane can omit
`approval.runtime_sha256`. Host verifies the channel and measures the running image.
Oracles signs the observed `measurement.runtime_sha256` and Plane retains it with
the scorecard. Two builds can qualify under the same revision. An explicit approval
hash still requires an exact match.

The TEST startup fixture can replace an active pinned Jetson revision once when
all other terms match. Cancelled plans and revisions remain cancelled.

See [Plane registration](https://github.com/hyperme-sh/plane/blob/main/docs/features/jetson-channel.md),
[Host measurement](https://github.com/hyperme-sh/host/blob/main/docs/features/fleet-relay.md#jetson-benchmark-channel)
and [Oracles verification](https://github.com/hyperme-sh/oracles/blob/main/docs/features/fleet-verifier.md#jetson-benchmark-channel).

## Native fleet channels

The Metal fleet runner `host-fleet-metal-decode-v1` has no container image.
Host downloads the executable and companion signature for each job and
checks the channel, signing role and architecture. The signed measurement
records the executable hash and collector commit.

The amd64 Vulkan fleet runner follows
`ghcr.io/hyperme-sh/llama-runtime:latest-vulkan`. Host checks the image
against the Vulkan variant in the signed TEST manifest. Each hardware
class retains its own revision and results across channel updates.

When a fleet approval omits the runtime hash, the recorded build identities
can change without a new approval. Explicit pins still apply. Standalone
native certification keeps its separate executable policy.

See [Plane registration](https://github.com/hyperme-sh/plane/blob/main/docs/features/jetson-channel.md#native-fleet-channels),
[Host measurement](https://github.com/hyperme-sh/host/blob/main/docs/features/fleet-relay.md#native-fleet-channels)
and [Oracles verification](https://github.com/hyperme-sh/oracles/blob/main/docs/features/fleet-verifier.md#native-fleet-channels).
