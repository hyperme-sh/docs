# Signed network genesis and mutual peering

Status: planned (pre-v1, HM-044).
Related: [public roadmap](../planning/roadmap.md),
[delivery shapes](../architecture/delivery-shapes.md),
[control plane](../public-bundle/control-plane.md),
[s3r.ch identity](../design/v0-plus-design-paper.md),
[HM-024 cross-plane grants](https://github.com/hyperme-sh/plane/issues/1).
Owning coordination: [FyberLabs/SociACL](https://github.com/FyberLabs/SociACL).

Hypermesh operators run multiple **networks**: Spanopticon-backed tenants with
Postgres and HTTPS origins, Plane control APIs, and browser-only GunDB meshes on
s3r.ch. Today, peering between those networks relies on static configuration and
unsigned keys. HM-044 replaces that with **signed genesis**, **delegated
operational keys**, and **canonical mutual peering records** so every verifier —
Spanopticon scenarios, Plane admission, gateway policy, and browser clients —
uses one identity and trust model.

## Goals

- A stable, self-certifying **network identity** that survives TLS, endpoint, and
  operational key rotation.
- **Mutual** peering with explicit capabilities, expiry, and revocation — not
  transitive trust or a global directory.
- **CLI and portal parity**: the same signed JSON artifacts for operators and
  admins.
- Honest **consistency boundaries**: strong checks where leases carry value;
  eventual peer behavior where browsers and GunDB dominate.

## Self-certifying `NetworkId`

The canonical network identifier is:

```text
NetworkId = net:<sha256(canonical_genesis_json)>
```

`canonical_genesis_json` is UTF-8 JSON with a fixed field order and normalized
whitespace before hashing. Verifiers recompute the hash from the genesis record
they trust; they never assign or rename `NetworkId`.

Two genesis styles share this verifier:

| Style | Who signs genesis | Typical deployment |
| --- | --- | --- |
| **Founder-signed** | Network founder key (often HSM- or Key Vault–backed) | Spanopticon tenants (`hyperme.sh`, production Plane stacks) |
| **Self-signed** | Locally generated key in the browser or operator CLI | External or browser-only GunDB meshes (`s3r.ch`, community nets) |

Human-facing names (`hyperme.sh`, `s3r.ch`, `tennesseewindage`) are **signed
domain or label claims** attached to genesis or later network statements. They
help operators and UIs; they are not the primary cryptographic identity.

## Four-layer key separation

Trust is layered so day-to-day operations never require touching genesis material.

```text
Genesis (seq 0)
  └── Root (network-rotate)
        ├── Operational key opKey (network-delegate), time-bounded
        └── Mutable network-endpoint (HTTPS origin or relay list + WebRTC flag)
```

| Layer | Record type | Purpose |
| --- | --- | --- |
| **Genesis** | `seq: 0` | Binds `NetworkId`, initial root, network class (Spanopticon vs browser-only), and optional label claims. |
| **Root** | `network-rotate` | Long-lived signing key for delegations and endpoint updates. Rotation is signed by the previous root or genesis. |
| **Operational** | `network-delegate` | Short-lived `opKey` used for peering grants, admission tickets, and high-volume data-plane signatures. |
| **Endpoint** | `network-endpoint` | Mutable reachability: HTTPS origin for Spanopticon tenants, or relay URLs plus a WebRTC capability flag for browser-only GunDB networks. |

Rotating `opKey`, TLS certificates, or endpoints **does not** change `NetworkId`
or invalidate mutual peering grants keyed on `(tenant_id, peer_network_id)`.

Portal sign-in (IdP or wallet) authorizes **who may sign** network statements on
behalf of a tenant. It is not the cryptographic root of trust; genesis and root
keys remain authoritative.

## Crypto agility and genesis key strength

All signature envelopes are **algorithm-agile**:

- Every envelope carries an `alg` tag; verifiers reject unknown algorithms.
- Minimum security strength is **256-bit** classical equivalence.
- Default signing is **ES384**; **ES256** is used where WebCrypto or wallet
  stacks require it.
- A **`coSig` extension hook** reserves hybrid post-quantum co-signing (for
  example ML-DSA alongside ECDSA) without changing `NetworkId` or peering grant
  keys.

Genesis keys for Spanopticon tenants should use the **strongest available
platform backing** (HSM, Azure Key Vault, or equivalent). Browser-only networks
generate genesis keys locally; their shorter `opKey` TTLs compensate for weaker
storage.

Algorithm or key upgrades happen through signed rotation records on the root
layer. Peers refresh cached `opKey` material from signed delegations; they do not
re-run genesis.

## Canonical mutual peering

Static unsigned Ed25519 peering configuration is replaced by signed, canonical
JSON records:

| Record | Meaning |
| --- | --- |
| `peer-request` | Initiator asks to peer; names `tenant_id`, `peer_network_id`, requested capabilities, and proposed expiry. |
| `peer-accept` | Responder accepts; mutual capabilities and expiry are binding on both sides. |
| `peer-revoke` | Either party ends peering early; verifiers fail closed after the revoke `seq`. |

Records are keyed on **`(tenant_id, peer_network_id)`**. Capabilities are
explicit scopes (for example read catalog metadata, admit lease handoff preview,
GunDB namespace sync for a named graph).

### Default TTLs

| Artifact | Spanopticon tenant | Browser-only GunDB |
| --- | --- | --- |
| `opKey` (`network-delegate`) | 30 days | 7 days |
| Mutual `peer-accept` | 180 days (renewable) | 180 days (renewable) |

Renewal is a new signed accept (or delegate) chain; verifiers treat expired grants
as absent.

### Operator CLI and portal parity

The peering operator CLI ships inside **`hyperme-sh/plane`**. It reads and writes
the **same canonical signed JSON** as the control-plane portal peering admin UI.
No alternate wire format or shadow config files.

## Fault tolerance and consistency

| Deployment | Consistency model | Monotonic rule |
| --- | --- | --- |
| **Spanopticon tenant** | Strong (Postgres compare-and-set) | Network and peering `seq` floors reject forks immediately — required for value-bearing Hypermesh leases. |
| **Browser-only GunDB** | Eventual / AP among peers | Local IndexedDB holds monotonic `seq` floors; conflicting `seq` triggers **fork-freeze** until operators resolve out of band. |

**Verification policy**

- **Fail closed** on expired, revoked, unknown, or forked peers.
- **Fail open** only for transient endpoint refresh within an unexpired
  `network-endpoint` and valid `opKey` TTL (cached relay or HTTPS target may
  change; trust does not).

**Recovery for `tennesseewindage` (initial policy)** — freeze-only:
`freeze-until-out-of-band-proof`. Automated merge or winner-election is out of
scope for pre-v1.

## Scaling and scope boundaries

**In scope for pre-v1**

- **Bilateral sparse peering** indexed by `(tenant_id, peer_network_id)` — no
  transitive mesh, global DHT, or BFT quorum.
- **`NetworkId`-partitioned GunDB namespaces** so sync volume scales with explicit
  peers, not the whole network graph.
- Hot-path caches: `(networkId → opKey, headSeq)` for data-plane verification
  without rereading full chains.

**Explicitly later (v1 / post-v1)**

| Extension | Horizon |
| --- | --- |
| Automated AI-driven peering policies | v1+ |
| ML-DSA hybrid `coSig` on production paths | v1+ |
| Multi-witness revocation | post-v1 |
| Non-Spanopticon server backends with the same peering contract | post-v1 |
| [HM-024](https://github.com/hyperme-sh/plane/issues/1) cross-plane lease handoffs | v1 |

## Contract-then-spec vertical slices

Deliver in dependency order. Sizes are engineering scope (see
[sizing and slices](../planning/sizing-and-slices.md)).

| # | Size | Owner | Outcome |
| --- | --- | --- | --- |
| 1 | S | [FyberLabs/SociACL](https://github.com/FyberLabs/SociACL) | Canonical JSON schemas, signature envelope rules, and verifier test vectors for genesis, delegate, endpoint, and peering records. |
| 2 | M | [hyperme-sh/spanopticon](https://github.com/hyperme-sh/spanopticon) | Draft integration scenario and failing stubs that assert signed peering and `NetworkId` verification across services. |
| 3 | S | [FyberLabs/infra](https://github.com/FyberLabs/infra) | Key Vault / HSM bindings, genesis provisioning hooks, and fixture secrets for Spanopticon tenants. |
| 4 | M | [hyperme-sh/plane](https://github.com/hyperme-sh/plane) | Peering record persistence, admission checks on `(tenant_id, peer_network_id)`, and bundled operator peering CLI. |
| 5 | M | [hyperme-sh/controlplane-portal](https://github.com/hyperme-sh/controlplane-portal) | Admin peering UI reading and writing the same signed artifacts as the CLI. |
| 6 | M | [FyberLabs/s3r.ch](https://github.com/FyberLabs/s3r.ch) | Browser-only genesis, GunDB namespace partitioning, IndexedDB monotonic floors, and fork-freeze behavior. |
| 7 | M | [hyperme-sh/spanopticon](https://github.com/hyperme-sh/spanopticon) + [hyperme-sh/docs](https://github.com/hyperme-sh/docs) + [hypermesh-contract-authority](https://github.com/hyperme-sh/hypermesh-contract-authority) | Integration lane green on `main`, public docs aligned, and contract-authority hooks where durable peering attestations are required. |

A slice is complete when contract tests pass and the relevant Spanopticon
integration scenario is green on `main`.

## Open questions

- Exact capability vocabulary for first peering partners (catalog read vs lease
  admission preview).
- Whether `peer-request` requires counter-signature on first contact for
  browser-only initiators only, or for all network classes.