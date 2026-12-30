# Control plane API

The Hypermesh control plane is one product service on a shared plane: identity,
organizations, API keys, payments, and an HTTP edge in front. The Hypermesh
service owns the market domain. Chat completions are not one of its routes.

Service code and OpenAPI live in the service repositories. Spanopticon renders
a plane from those images. See [Planes and deployment](planes.md).

Prefix: `/api/v1/hypermesh`.

Test plane:

| Surface | Host |
|---|---|
| REST and portal API | `https://api.test.hyperme.sh` |
| Chat completions | `https://chat.test.hyperme.sh` |
| Portal | `https://portal.test.hyperme.sh` |

Production uses the same paths on the production API and chat hosts.

## What the Hypermesh service owns

Auth, payments, and API keys stay in their own services. The Hypermesh service
owns:

1. **Hardware class registry.** Class id, vendor, SKU, module, memory, image
   identity, certification suite, and the envelope measured for that class.
2. **Device registry.** The host organization, class, serial or module
   identity, hardware intake, certification state (green, suspended, or never
   run), heartbeat, image hash, and any loaded catalog entry. Enrollment
   tokens are stored as a hash. Raw tokens stay out of logs and events.
3. **Certification scheduling.** The service schedules host certification and
   records pass or fail. The host agent runs the suite.
4. **Model catalog and loaded instances.** Full Model only. A catalog row is
   the pinned artifact. A loaded-instance check is that artifact answering on
   a green device.
5. **Lease lifecycle.** States run `offered` → `paid` → `starting` → `active`,
   and end in `ended`, `failed`, or `refunded`.
6. **Host agent contract.** Enroll tokens, heartbeats, the job queue, tunnel
   assignment, and lease start or stop.
7. **Payout signal.** When a green window completes, the service emits
   `hypermesh.payout.due.v1`. The payment service creates the Stripe Connect
   transfer. See [Payments](payments.md).

Catalog and certification scheduling are platform-wide. Renters see inventory
across host organizations. Launch tenancy is one marketplace tenant. Host
shops are organizations. Renters are users. Host and renter permissions are
organization ACL on that tenant. An enterprise renter that needs its own
database tenant is a later cut of the same model.

## Lease flow

1. The renter selects a Your Model class or a Full Model catalog id.
2. The service selects a matching green device. Full Model also requires a
   green loaded-instance check.
3. The renter pays through the payment service. v0 payment is USD
   through Stripe. See [Payments](payments.md).
4. On `payment.succeeded.v1`, if the device is still green, the lease moves
   from `paid` through `starting` to `active` and the gateway receives a
   ticket. If it is not green, the payment is refunded.
5. An active Your Model lease is reserved time. An active Full Model lease
   meters tokens at the endpoint plus loaded hours.
6. A green window records the host share and the payment service creates the
   Connect transfer.
7. A certification or instance-check failure mid-lease stops the work and
   follows the refund rules in [Payments](payments.md).

The service assigns the gateway, the host, the WireGuard peer record, and the
lease ticket. After the ticket exists, chat goes to the gateway. The control
plane does not proxy tokens.

## Renter surface

One REST API. Humans and external API clients both use it.

**Catalog and classes.** `GET /api/v1/hypermesh/catalog` lists Full Model
rows for classes marked public. `GET /api/v1/hypermesh/classes` lists those
public classes. `GET /api/v1/hypermesh/nodes` lists public machines as a class
plus a short id, without serial, organization, keys, or device id.
`GET /api/v1/hypermesh/pricing/transparency` returns the active public pricing
summary for those classes. These reads are unauthenticated. Checkout, lease,
and chat stay authenticated.

**Lease.** The renter creates a lease for a catalog id (Full Model) or a class
(Your Model), pays, and receives a lease id. The paid lease is what authorizes
chat. The gateway refuses a completion without one.

**Usage.** Token and time accounting stay on the lease. Full Model meters the
endpoint. If the endpoint meter and the host disagree, the renter is charged
the lower figure until a certification run replaces that rule.

**Your Model data plane.** A Your Model lease is a reserved window on a
certified class, with the runtime the host starts. Weights the renter brings
stay uncertified. Renters reach the machine through the gateway. The renter
does not receive a WireGuard key.

OpenAPI for the deployed service is the contract for request bodies. The
shapes above are the stable roles of the API.

## Three ways in

| Who | Credential | Where it is used |
|---|---|---|
| Human in the portal | Plane OIDC session (Keycloak). The portal calls REST as that user. | Catalog, payment, leases, API-key minting, host status. |
| Human on the CLI or visor | Native-app OAuth against the same Keycloak realm. Loopback on an ephemeral port with PKCE, or a device code when there is no browser. The refresh token stays in the OS keychain, shared by the CLI and the visor. | Same REST API. No long-lived human API key. |
| Agent or script | API key from the API-key service, scoped to the tenant and organization. | Control plane and the chat host. |
| Paid chat | The credential above plus a paid, active lease ticket. | Gateway only. |
| Host | `device_secret` after enroll (`hm_dev_…`), sent as `Authorization: Bearer` with `X-Tenant-ID`. | Agent routes under `/api/v1/hypermesh/agent/`. |
| Gateway | Service credential `hm_gw_…`. | Ticket pull, tunnel map, metrics. |

Keycloak brokers for human login are Microsoft, GitHub, and Google. The portal
mints API keys for scripts. Scripts do not open a browser.

Chat also requires a paid lease. Portal, CLI, and visor humans use the plane
OIDC flow above.

## Host agent routes

The agent is the other side of this service. Shipped calls:

| Call | Path |
|---|---|
| Enroll | `POST /api/v1/hypermesh/agent/enroll` |
| Heartbeat | `POST /api/v1/hypermesh/agent/heartbeat` |
| Job pull | `GET /api/v1/hypermesh/agent/jobs?device_id=` |
| Job result | `POST /api/v1/hypermesh/agent/jobs/{id}/result` |
| Tunnel | `GET` and `POST` under `/api/v1/hypermesh/agent/tunnel` |

Job kinds the current agent accepts:

| `kind` | What the host does |
|---|---|
| `path_b` | Certification run. The historical name is the wire value. |
| `compact_cert` | Compact certification run. |
| `instance_check` | Live check of the loaded model. |
| `lab_pull` | Download a model file into the cache after a free-space check. |
| `model_evict` | Remove a privately delivered model from the cache. |
| `lease_start` | Start the inference container for the lease. |
| `lease_stop`, `lease_cancel`, `lease_expiry` | Stop and remove that lease container. |
| `sell_pause` | Persist selling paused or resumed. |

`lease_start` refuses to start without a tunnel address, a model file, and a
valid runtime image reference under the host/plane contract. Tag acceptance is
a coordinated host/plane change; older validators may still reject it. Consult
the owning release contract rather than assuming a docs update changes the API.
The container runtime on Jetson is `nvidia`. An omitted
GPU backend means `cuda-jetson`.

Heartbeat and job calls send the device secret and `X-Tenant-ID`. The enroll
token is single use. The agent stores the device secret in its state directory
at mode `0600` and does not store the enroll token.

## Events

Domain events use the envelope `controlplane.events.v1`. Each service writes events to its own
PostgreSQL outbox, and an authenticated HTTP relay delivers them to the consumer's inbox. Heartbeats, jobs, tunnel
updates, and gateway pulls stay HTTPS request/response. They are not bus
messages.

| `event_type` | When |
|---|---|
| `hypermesh.device.enrolled.v1` | Device accepted after hardware intake. |
| `hypermesh.cert.path_b.passed.v1` | Certification suite passed. |
| `hypermesh.cert.path_b.failed.v1` | Certification suite failed. New leases suspend. |
| `hypermesh.instance.check.failed.v1` | Loaded-instance check failed. Full Model drops. |
| `hypermesh.lease.started.v1` | Lease became `active`. |
| `hypermesh.lease.ended.v1` | Window completed green. |
| `hypermesh.lease.failed.v1` | Mid-lease failure and refund path. |
| `hypermesh.payout.due.v1` | Host share owed for a green window. |

The certification event names still contain `path_b`. That segment means the
certification suite. The successor names are `hypermesh.cert.passed.v1` and
`hypermesh.cert.failed.v1`. Subscribe to the names the deployed service emits.

Payloads carry ids, class, catalog id, hashes, pass or fail, and money as
integer cents or USDC atoms. Enrollment tokens, Stripe secrets, host private
keys, and renter prompts stay off the bus.

The service consumes `payment.succeeded.v1` to move a lease from `paid` to
`starting`.

## Minimal catalog read

```bash
curl -fsS https://api.test.hyperme.sh/api/v1/hypermesh/catalog
```

A catalog id is certified when its artifact hash and measured envelope are
present. A row without those fields is not a certified Full Model.

Chat against a paid lease is documented in
[Inference gateway](inference-gateway.md).

## AIuditor operator sessions

[Edge session translation](https://github.com/hyperme-sh/controlplane-edge/blob/main/docs/features/aiuditor-sessions.md)
lets the operator verify tenant sessions without receiving the issuer key.
Edge validates tenant or API-key exchange sessions and signs the same claims
with a dedicated key shared only with AIuditor. The operator's key has no
authority over other services. Plane authenticates native lease operations
separately using its machine credential.
