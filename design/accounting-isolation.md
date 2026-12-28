# Provider-neutral accounting and public services

Source: docs #483. Target v0. XL overall; split into the owner issues below.
This design supersedes the older OSS roadmap's treatment of payments-access as
necessarily private and its crypto-first public adapter sequence. Private hosted
money handling remains private. Product versions do not select package versions.

## Boundary and contract

Open services exchange opaque accounting references and integer quantities. The
private hosted backend owns payment-provider IDs, currency calculations, fees,
tax, settlement and payout state. Stripe remains the hosted payment rail. Internal
tokens/hours are quota units, not a Fyber currency or redeemable customer wallet.

The `controlplane-accounting` package lives only in the standalone [hyperme-sh/controlplane-accounting](https://github.com/hyperme-sh/controlplane-accounting) repository ([decision 11](v0-plus-design-paper.md#d8-accounting-repo)). Copies in controlplane-billing, plane or infra are not allowed, and every consumer depends on the standalone package. It owns the protocol, internal and
none backends, HTTP adapter and fakes. Extract neutral ports from billing first.
Every call carries tenant and subject scope. Every mutation, including commit,
release and settlement, takes an idempotency key; reuse with different payloads
is a conflict. A replay returns the original result without another mutation.

| Operation | Required behavior |
|---|---|
| capabilities | Supported units and operations, optional checkout capability |
| quote | Integer amount/unit, scope, resource, expiry and opaque quote ID |
| reserve | Bind subject, quote and quantity atomically; reject expiry/over-quota |
| commit | Consume allowed usage once; prevent committing beyond reservation |
| release | Free only unused allocation; repeat safely |
| record_usage | Meter/unit/quantity and deduplication independent of payment state |
| balance / entitlement | Scoped reads; one organization's reference grants nothing in another |
| settle | Optional backend capability, idempotent per period and scope |
| grant | Plane operator extension for the internal backend |

Quantities use `{amount: int, unit: str}` with a declared smallest unit and valid
range; no floats or implicit unit conversion. Negative usage and overflow fail.
Events `accounting.reserved.v1`, `accounting.committed.v1`,
`accounting.released.v1` and `usage.recorded.v1` carry scoped opaque IDs and
integer quantities. Consumers tolerate duplicate delivery and additive fields.

## Backends

- `internal` is the default: PostgreSQL-backed quotas and usage, with
  explicit operator grants for users and organizations.
- `none` is an explicitly selected single-user/lab mode. It bypasses accounting
  limits, not authentication, tenant isolation or authorization. It records usage.
- `http` calls the configured accounting backend with service authentication,
  bounded timeouts and idempotent retries. Missing/unhealthy configuration fails
  closed; there is no fallback to `none`.
- The private hosted implementation handles checkout, refunds and payouts behind
  that HTTP contract. Other optional adapters require their own contracts.

`ACCOUNTING_BACKEND=internal|none|http` selects the backend; `ACCOUNTING_URL` is
required for HTTP. Provider URLs and external checkout responses are validated
by the owning adapter; credentials stay outside public configuration and logs.

## Native lease contracts

For [native AIuditor checkout](https://github.com/hyperme-sh/plane/blob/main/docs/features/aiuditor-contracts.md),
Plane checks the operator's signed lease response against the requested
tenant, lease, parties, meters and reservation window. Internal checkout
requires an internal accounting binding without a payment rail. The
contract alone cannot establish payment or authorize settlement.

## Granting internal quota

Send `POST /api/v1/hypermesh/accounting/grants` through the existing Hypermesh
edge prefix, on plane's existing admin API. Send
`Authorization: Bearer <tenant-session JWT>`, `X-Tenant-ID`, and
`Idempotency-Key`. In v0 the caller must be a human tenant session bound to
the target tenant, holding the existing `operator:resolve` permission.
Organization API keys, their exchange JWTs, renter credentials, and internal
service credentials are refused. There is no new role and no cap below the
signed 64-bit ledger limit. A dedicated grant permission and policy limits
are planned for v1.

```json
{
  "scope": {"kind": "organization", "id": "15c18aba-adfd-4a81-9477-38abcf2b988e"},
  "quantity": {"amount": 3600000, "unit": "milliseconds"},
  "reason": "Initial allocation for the research team"
}
```

The grant target is a user or an organization, identified by UUID, within the
authenticated tenant. The body carries an integer `{amount, unit}` quantity and
a reason. Quantity follows the contract above: no floats or implicit unit
conversion. There is no cap other than the signed 64-bit ledger limit. Overflow
and negative amounts fail. The reason is required.

The idempotency key is required. A replay with the same key and body returns
the original result. The same key with a different body is a conflict. Use the
same key and body if the outcome of a request is unknown.

A `200` response is the accounting `Balance` for that scope and unit.

| Status | Meaning |
|---|---|
| `401` | Missing or invalid human session |
| `403` | Credential type, permission or tenant binding refused |
| `409` | Replay conflict, or the backend is `none` or `http` |
| `422` | Invalid quantity, missing reason, or other invalid fields |

Plane calls the internal ledger through a separate grant-only backend. The
lease backend continues to deny `grant`. For `none` and `http`, Plane refuses
the request before writing anything. The hosted HTTP backend handles grants
through its owner.

Plane adds a grant audit table to its existing PostgreSQL database. The
`Idempotency-Key` replay record, the ledger entry, and the grant audit row
are written in one PostgreSQL transaction: if any write fails, all roll
back, so a retry after a partial failure can never double-grant. No grant
exists without its audit row. A replay keeps the original actor and adds no
audit row or quota. The audit table and internal ledger share the same Plane
database so a rollback discards all three writes. The accounting library
receives no operator identity or credentials.

`hypermesh login --operator` uses Keycloak's OAuth device code flow to get a
per-session user token for the tenant, then obtains the tenant-bound session
from Auth. It does not accept a pasted or long-lived human token. Existing
organization API-key login remains available for its current commands and
cannot call this route. `hypermesh accounting grant` sends the operator
session and displays the balance. Portal UI is planned for v1.

## Dependency order and sizing

1. Billing extraction and neutral contract: L, medium confidence,
   [billing #21](https://github.com/hyperme-sh/controlplane-billing/issues/21).
   Package ownership is decided: the standalone controlplane-accounting repository (2026-11-27).
2. Internal/none/HTTP implementations and reusable conformance: L. Contract tests
   cover concurrency, replay, unit mismatch, scope confusion and backend outage.
3. Plane L [#87](https://github.com/hyperme-sh/hypermesh-plane/issues/87), AI service
   M [#22](https://github.com/hyperme-sh/ai-service/issues/22), marketplace L
   [#20](https://github.com/hyperme-sh/marketplace-service/issues/20), AIuditor M
   [#69](https://github.com/hyperme-sh/aiuditor/issues/69), payments-access M
   [#23](https://github.com/hyperme-sh/payments-access/issues/23), portal L
   [#93](https://github.com/hyperme-sh/controlplane-portal/issues/93) adopt the
   interface in that order. Hosted behavior remains on its existing path until
   the hosted adapter is compatible; extraction alone must not disable payments.
4. Payment-service implements the hosted HTTP contract (L), then consumer contract
   checks establish compatibility without requiring matching builds.
5. Secret, license and private-content checks of source and container images
   (M per entangled owner, S per simple owner), then public container publication
   and the remaining Apache repositories under
   [infra#993](https://github.com/FyberLabs/infra/issues/993). Retain contributor
   guidance after removing private content. Review image contents and dependency
   graphs, not just source files. Some repositories may stay private until publication is authorized;
   public docs come later. Hosted payment and billing stay private.

Simple cleanup owners already have issues: product-template #23, TURN #17,
oracles #30, orchestrator #17 and verification #108. Their independence makes
them practical early work. Public container images require public dependencies;
private jobs remain on debrunners until that transition. Do not remove private
dependency credentials prematurely or send private jobs to hosted runners.

Research: bound the quota ledger's concurrency model, decide unsupported optional
operations, and settle the HTTP error/version contract before consumer migration.
Repository visibility, publication and releases are distinct owner actions. A
merged preparation PR does not perform them.

## Remaining library and wallet work — 2026-11-15

Extraction and the internal/none/HTTP implementations are complete under Billing
#21/#25. The library lives only in the standalone controlplane-accounting
repository. The staged copy in private billing, plane's vendored copy and infra's
publication copy are deleted ([decision 11](v0-plus-design-paper.md#d8-accounting-repo)). Service containers and this
library's public dependency path are distinct publication boundaries.

Decision 1 covers Fyber's hosted network ([decision 1](v0-plus-design-paper.md#d14-payments)).
Wallet-funded and USDC payments are not in v0 on the hosted network. Hosted
USDC is planned later work and needs its own design; Payment #100 is
superseded as a v0 hosted design. The controlplane-sdk wallet, USDC and SIWE
APIs belong to the crypto SDK, a separate planned system, and are not cut
(SDK #47 is not superseded by this lock). SIWE sign-in for s3r.ch stays and
is separate from enterprise accounting.
