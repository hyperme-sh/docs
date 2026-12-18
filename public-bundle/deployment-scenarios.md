# Deployment scenarios

An organization can run Hypermesh in its own network: its hosts, its
Keycloak realm, and its own accounting. This page describes three shapes.

| Shape | What it is |
|---|---|
| Minimal | The smallest self-hosted setup the public services can start. |
| Typical | A team deployment: one control plane, its own gateway, desktops, and hosts. |
| Full enterprise | The typical deployment plus availability, organization policy, monitoring, and backups. |

Hypermesh is in production with paying customers. Hosted-market charges are
described in [Payments](payments.md). A self-hosted plane uses the accounting
on this page.

A running service follows a version tag. A deployment names a minor line,
or one release tag on it, and picks up later patches on that line. Before v1,
a new minor line may break compatibility, so moving to one is a planned
upgrade. Binary packages use the same version. A
digest is optional provenance for the bytes a tag resolved to. The running
service is not selected by a digest.

Spanopticon writes Compose and Kubernetes files. It does not deploy
resources, provision credentials, or publish images. There is no single
public Compose or Helm chart that starts every Hypermesh service. Each
service starts from its own repository. A packaged plane chart is planned
for v1.

Pieces that are not in the public repositories yet are marked **planned for
v1**.

## Public repositories

Process means a service you run. Library means code the services import.
Client means a program on a person's machine.

| Repository | Kind | Role |
|---|---|---|
| [spanopticon](https://github.com/hyperme-sh/spanopticon) | Templates | Compose and Kubernetes generator, runtime contract, settlement adapter sample. |
| [controlplane-keycloak](https://github.com/hyperme-sh/controlplane-keycloak) | Config | Realm `controlplane`, clients, and broker reconcile scripts. Keycloak itself is separate. |
| [auth-service](https://github.com/hyperme-sh/auth-service) | Process | Login, token checks, tenant sessions. |
| [user-service](https://github.com/hyperme-sh/user-service) | Process | Users, groups, organizations. |
| [acl-service](https://github.com/hyperme-sh/acl-service) | Process | Casbin decisions and SociACL shares. |
| [api-keys-service](https://github.com/hyperme-sh/api-keys-service) | Process | Create, list, and revoke tenant API keys. |
| [controlplane-edge](https://github.com/hyperme-sh/controlplane-edge) | Process | HTTP front door for control-plane APIs. Chat stays on the gateway. |
| [hypermesh-gateway](https://github.com/hyperme-sh/gateway) | Process | Ticket check, WireGuard, and chat proxy. |
| [hypermesh-ticket](https://github.com/hyperme-sh/hypermesh-ticket) | Library | Signs and verifies `hm1` lease tickets. |
| [hypermesh-contract-authority](https://github.com/hyperme-sh/hypermesh-contract-authority) | Process | Durable one-hour self-use lease records. |
| [hypermesh-host](https://github.com/hyperme-sh/hypermesh-host) | Host | Installer and agent on the machine that serves inference. |
| [hypermesh-bench](https://github.com/hyperme-sh/hypermesh-bench) | Host tool | Sustained-load certification harness. |
| [hypermesh-cli](https://github.com/hyperme-sh/hypermesh-cli) | Client | Catalog, leases, and chat. |
| [hypermesh-visor](https://github.com/hyperme-sh/hypermesh-visor) | Client | Local Linux desktop daemon. |
| [hypermesh-conductor](https://github.com/hyperme-sh/conductor) | Client | Loopback proxy in front of model providers. |
| [hypermesh-vscode](https://github.com/hyperme-sh/hypermesh-vscode) | Client | Editor command that sends one completion. |
| [controlplane-sdk](https://github.com/hyperme-sh/controlplane-sdk) | Library | Generated REST clients and Keycloak examples. |
| [controlplane-api](https://github.com/hyperme-sh/controlplane-api) | Library | Shared HTTP settings, health, and metrics. |
| [controlplane-core](https://github.com/hyperme-sh/controlplane-core) | Library | Shared compatibility layer. |
| [controlplane-db](https://github.com/hyperme-sh/controlplane-db) | Library | Schema and sessions for PostgreSQL. |
| [controlplane-events](https://github.com/hyperme-sh/controlplane-events) | Library | `controlplane.events.v1` envelopes and the outbox and inbox helpers. |
| [controlplane-identity](https://github.com/hyperme-sh/controlplane-identity) | Library | Keycloak, API-key, and session checks. |
| [controlplane-models](https://github.com/hyperme-sh/controlplane-models) | Library | Shared domain contracts. |
| [controlplane-proto](https://github.com/hyperme-sh/controlplane-proto) | Library | ContractEcho protocol buffers. |
| [controlplane-tenancy](https://github.com/hyperme-sh/controlplane-tenancy) | Library | Tenant context. |
| [controlplane-tests](https://github.com/hyperme-sh/controlplane-tests) | Library | Schema comparison helpers. |

AIuditor is open source. An enterprise license with SOC 2 support is
available. A public install link for that service is planned for v1. Conductor
and the gateway already call it, as the enterprise section describes.

## Self-hosted accounting

Self-hosted deployments account usage in internal tokens and hours. The
default is an internal ledger. The same accounting interface can be set to
`none` or to an external billing adapter. An adapter can return a crypto
receipt. The packaged selector is **planned for v1**.

Two public pieces are what you run until that selector ships.

**One-hour self-use records.**
[hypermesh-contract-authority](https://github.com/hyperme-sh/hypermesh-contract-authority)
stores one reserved hour for a lease. The caller sends `X-Internal-Token` and
`X-Tenant-ID` to `POST /v1/contracts/fulfill`. The body carries a lease,
renter, and host, and the meters `wall_time` and `capacity_block`. The
service rejects financial fields and stores contracts in its own PostgreSQL
database.

**Settlement adapter.**
[examples/settlement](https://github.com/hyperme-sh/spanopticon/tree/main/examples/settlement)
is a separate process. `SettlementPort.settle` accepts a signed intent:
wallet, atomic amount, asset, network, and an idempotency key. The response
status is `accepted`, `refused`, or `pending`, plus an opaque
`processor_reference`. The operator supplies the `Processor`. The included
sample writes a local ledger. A production adapter reconciles that rail's own
operation id before it retries an effect. A lease-ended event is a fact about
the lease. Wallet authority is a separate decision in the adapter.

Hosted-market card and bank payout settings stay in [Payments](payments.md).

## Minimal

One organization, one machine for the control plane, internal hour records,
and a single gateway process. Brokers, desktops, and more gateways are added
in the typical shape.

### What runs

| Piece | Repository |
|---|---|
| Keycloak realm | [controlplane-keycloak](https://github.com/hyperme-sh/controlplane-keycloak) |
| Login and tenant sessions | [auth-service](https://github.com/hyperme-sh/auth-service) |
| Directory | [user-service](https://github.com/hyperme-sh/user-service) |
| Authorization | [acl-service](https://github.com/hyperme-sh/acl-service) |
| API keys | [api-keys-service](https://github.com/hyperme-sh/api-keys-service) |
| HTTP edge | [controlplane-edge](https://github.com/hyperme-sh/controlplane-edge) |
| One-hour records | [hypermesh-contract-authority](https://github.com/hyperme-sh/hypermesh-contract-authority) |
| Chat gateway | [hypermesh-gateway](https://github.com/hyperme-sh/gateway) |
| Ticket library, inside the gateway | [hypermesh-ticket](https://github.com/hyperme-sh/hypermesh-ticket) |
| CLI pointed at this plane | [hypermesh-cli](https://github.com/hyperme-sh/hypermesh-cli) |

The edge setting `CPEDGE_HYPERMESH_SERVICE_URL` is where catalog, device,
lease, and host-agent routes are attached. A public image and install for
that product service are **planned for v1**. The CLI, host agent, and gateway
already call those routes.

```mermaid
flowchart LR
  cli[hypermesh-cli]
  edge[controlplane-edge]
  auth[auth-service]
  user[user-service]
  keys[api-keys-service]
  acl[acl-service]
  kc[Keycloak]
  pg[(PostgreSQL)]
  ca[contract-authority]
  capg[(Contract authority PostgreSQL)]
  gw[hypermesh-gateway]
  product["Product service planned for v1"]

  cli --> edge
  cli --> gw
  edge --> auth
  edge --> user
  edge --> keys
  edge --> acl
  edge -.-> product
  auth --> kc
  auth --> pg
  user --> pg
  keys --> pg
  acl --> pg
  product -.-> ca
  ca --> capg
  product -.-> gw
```

### Dependencies

- PostgreSQL. Each service owns its database, including the contract authority.
  api-keys-service documents PostgreSQL 16 for its local database.
- Keycloak, which the operator runs.
  [controlplane-keycloak](https://github.com/hyperme-sh/controlplane-keycloak)
  supplies the realm file.
- Sign-In with Ethereum needs a short-lived challenge store, one challenge per
  subject. Auth stores these challenges in its own PostgreSQL database.
- Python 3.13 and uv 0.11.26 for the control-plane services.
- Domain events in each service's own PostgreSQL outbox, delivered by an authenticated HTTP relay into the consumer's inbox.

### Optional s3r.ch relay peer

If the deployment also runs s3r.ch, its Gun data volume is relay peer storage
for the client mesh. Each control-plane service keeps its durable state in
its own PostgreSQL database. This includes the contract authority's records
and Auth's SIWE challenges.

### Bring-up

Keep secrets in the operator's secret store.

1. Create a PostgreSQL database and role for each service.
2. Import the realm. From a
   [controlplane-keycloak](https://github.com/hyperme-sh/controlplane-keycloak)
   release, copy `keycloak/import/controlplane-realm.json` into Keycloak's
   import directory and start Keycloak with `--import-realm`. The realm name
   is `controlplane`. The current release tag is
   [v0.24.1](https://github.com/hyperme-sh/controlplane-keycloak/releases/tag/v0.24.1)
   on the 0.24 line. After the realm exists, reconcile from that tag:

   ```sh
   export KEYCLOAK_INTERNAL_URL=http://127.0.0.1:8081
   export KC_BOOTSTRAP_ADMIN_USERNAME=admin
   export KC_BOOTSTRAP_ADMIN_PASSWORD='replace-me'
   python3 keycloak/configure_idp_brokers.py
   ```

   Leave each broker's client id empty to skip that broker. Put TLS in front
   of any Keycloak other machines can reach. The checked-in
   `controlplane-m2m` secret is a placeholder. Replace it before any client
   uses that account. Edit the declaration's redirect URLs and web origins
   to this organization's hosts before import.
3. Before the first start of auth-service, apply the schema chains its README
   names (`platform`, `events`, and `hypermesh`) with `controlplane-db`.
   Apply the chains named in each other service README before starting that
   service.
4. Start auth-service, user-service, acl-service, and api-keys-service on
   their minor lines: auth-service 0.2, user-service 0.1, acl-service 0.1,
   and api-keys-service 0.1. A later patch on that line replaces the running
   process. Each README has the process command `python -m <package>.main`. Set
   `DATABASE_URL`, `KEYCLOAK_ISSUER`, and `KEYCLOAK_JWKS_URL` to this realm.
   auth-service also needs `API_KEY_EXCHANGE_JWT_SECRET` and
   `KEYCLOAK_ALLOWED_CLIENT_IDS`. api-keys-service needs
   `API_KEYS_INTERNAL_TOKEN` set to a private value. An empty token, or the
   published development default, is rejected.
5. Start the edge:

   ```sh
   export KEYCLOAK_ISSUER=https://id.example/realms/controlplane
   export KEYCLOAK_JWKS_URL=https://id.example/realms/controlplane/protocol/openid-connect/certs
   export API_KEY_EXCHANGE_JWT_SECRET='replace-with-a-private-value'
   export API_KEYS_INTERNAL_TOKEN='replace-with-a-private-value'
   export CPEDGE_AUTH_SERVICE_URL=http://127.0.0.1:8001
   export CPEDGE_USER_SERVICE_URL=http://127.0.0.1:8002
   export CPEDGE_API_KEYS_SERVICE_URL=http://127.0.0.1:8003
   export CPEDGE_ACL_SERVICE_URL=http://127.0.0.1:8005
   export EDGE_VERSIONS_ACCESS=off
   uv run python -m controlplane_edge.main
   ```

   controlplane-edge is minor line 0.2 (package version 0.2.0). An unset
   upstream is omitted. A path whose upstream is unset answers 503.
   Set `CPEDGE_HYPERMESH_SERVICE_URL` when the product service from v1 is
   attached. Health is `GET /api/v1/health`.
6. Start the contract authority on a private network. The package version is
   0.1.0, so the deployment line is 0.1. The repository has not published a
   release tag, so this entry point is that package version in the source
   tree. When a `v0.1` line or a `v0.1.x` release tag is published, run that
   tag and pick up later 0.1 patches.

   ```sh
   export CONTRACT_AUTHORITY_TOKEN_FILE=/absolute/private/path/authority-token
   export CONTRACT_AUTHORITY_DATABASE_URL_FILE=/run/secrets/authority-database-url
   CONTRACT_AUTHORITY_MIGRATION_URL_FILE=/run/secrets/authority-migration-url uv run --frozen --no-dev hypermesh-contract-authority-migrate
   uv run --frozen --no-dev hypermesh-contract-authority
   ```

   Use a separate database role for the migration and verify the PostgreSQL
   server's identity with `sslmode=verify-full` and its trusted CA. The token
   is at least 32 random characters. `GET /health` needs no token. The
   listening port is 8080.
7. Start the gateway on minor line 0.1 (package `hypermesh-gateway-service`
   0.1.0). With no control-plane credential it serves health,
   version, and OpenAPI. Set `HYPERMESH_WG_APPLY=0` and
   `HYPERMESH_ASSIGNMENT_REFRESH_S=0` for that process-only start. When the
   product service is attached, set `HYPERMESH_TICKET_ED25519_PUBLIC_KEY` to
   the public key of the plane that signs tickets, `HYPERMESH_API_KEYS_URL`,
   `API_KEYS_INTERNAL_TOKEN`, `HYPERMESH_CONTROL_PLANE_URL`,
   `HYPERMESH_GATEWAY_SERVICE_SECRET`, and `HYPERMESH_TENANT_IDS`. Chat then
   requires WireGuard (`/dev/net/tun`, `CAP_NET_ADMIN`, `ip`, and `wg`).
   The interface, UDP port, and overlay address are the `HYPERMESH_WG_*`
   settings in the gateway README. Give each plane a non-overlapping overlay
   prefix.
8. Install the `hypermesh` and `hm` binaries from the CLI's release tag.
   No release tag is published yet. Point the binary at this plane with
   `HYPERMESH_API_BASE` (the edge) and `HYPERMESH_CHAT_BASE` (the gateway).
   Store the API key with `hypermesh auth login`.

Rendering a generic Spanopticon manifest is a separate step from starting
these processes. `scripts/new_plane.py` requires `--image` to be an image
reference with a lowercase SHA-256 digest (`name@sha256:` and 64 hex
digits). A version tag alone is refused. That is the generator's current
check, as
[docs/deployment.md](https://github.com/hyperme-sh/spanopticon/blob/main/docs/deployment.md)
describes it. The Hypermesh services above are still selected by minor line
or release tag. A digest recorded next to that tag is provenance for the
resolved bytes. `--assurance-config` selects `kyc`, `verification`, or
`both`. The generated image contract is
[docs/runtime-contract.md](https://github.com/hyperme-sh/spanopticon/blob/main/docs/runtime-contract.md).

## Typical

A production team. The minimal services run on their own, the gateway runs
on its own machine, people use the CLI and Visor on their desktops, and
Conductor calls model providers directly with each person's key.

### What runs

Everything in the minimal column, plus:

| Piece | Repository |
|---|---|
| Broker login (Microsoft, GitHub, Google) | [controlplane-keycloak](https://github.com/hyperme-sh/controlplane-keycloak) |
| Hosts | [hypermesh-host](https://github.com/hyperme-sh/hypermesh-host) |
| Certification harness on a host you measure | [hypermesh-bench](https://github.com/hyperme-sh/hypermesh-bench) |
| Desktop session | [hypermesh-visor](https://github.com/hyperme-sh/hypermesh-visor) |
| Local model proxy | [hypermesh-conductor](https://github.com/hyperme-sh/conductor) |
| Editor check | [hypermesh-vscode](https://github.com/hyperme-sh/hypermesh-vscode) |
| Integrator clients | [controlplane-sdk](https://github.com/hyperme-sh/controlplane-sdk) |

```mermaid
flowchart TB
  subgraph desks [Desktops]
    visor[Visor]
    conductor[Conductor]
    cli[CLI]
  end
  subgraph plane [Control plane]
    kc[Keycloak]
    edge[Edge]
    svc[auth user acl api-keys]
    pg[(PostgreSQL)]
  end
  subgraph data [Data plane]
    gw[Gateway]
    hosts[Hosts]
  end
  providers[Provider APIs]

  cli --> edge
  cli --> gw
  conductor --> providers
  edge --> svc
  svc --> kc
  svc --> pg
  gw --> hosts
```

### Dependencies

Everything in the minimal list, plus:

- Keycloak broker applications for the identity providers you enable.
- A gateway machine with kernel WireGuard. Userspace WireGuard is the
  fallback where the kernel module is absent. The host dials out to the
  gateway.
- Docker Engine and the NVIDIA container runtime on each Jetson host, installed
  before the host installer runs.
- A Linux desktop session for each Visor. Visor is a local daemon for that
  logged-in user.
- A writable journal directory on the machine that runs Conductor.
- PostgreSQL holds all data and events: each service writes its own outbox and
  an authenticated HTTP relay delivers events to the consumer's inbox. Kafka and
  Azure Service Bus are not used.

### Bring-up

Complete the minimal steps, then:

1. Enable brokers. Set `KC_IDP_MICROSOFT_*`, `KC_IDP_GITHUB_*`, and
   `KC_IDP_GOOGLE_*` to the organization's applications and run
   `python3 keycloak/configure_idp_brokers.py` again. Browser sign-in uses
   the public client `controlplane-frontend` (authorization code and PKCE).
   The realm defines `hypermesh-native` for Visor and the CLI (loopback
   PKCE, or a device code). The published CLI stores an organization API key
   and sends `X-Api-Key` and `X-Tenant-ID`. Host setup uses
   `hypermesh-host-setup`.
2. Put the gateway on its own machine. Set `FASTAPI_ENV=production` and
   `HYPERMESH_REQUIRE_KEY_VALIDATE=1` so API keys are checked with
   api-keys-service. The gateway pulls tickets and tunnels with
   `HYPERMESH_GATEWAY_SERVICE_SECRET` and posts usage counters back to the
   control plane. `hypermesh-ticket` checks the ticket locally. Chat is
   `POST /v1/chat/completions` on the gateway, forwarded to the host overlay
   address on port 8080.
3. Install the host binary on the `v0.1` line from
   [hypermesh-host](https://github.com/hyperme-sh/hypermesh-host). The
   current release tag is
   [v0.1.6](https://github.com/hyperme-sh/hypermesh-host/releases/tag/v0.1.6).
   Later patches on `v0.1` replace that binary. Guided
   enrollment completes for NVIDIA Jetson AGX Orin 64GB (JetPack 7.2.1 /
   L4T R39.2.1) and the Seeed reComputer Super J4012 (JetPack 6.2 / L4T
   36.4.3, or JetPack 7.2.0 / L4T 39.2.0). Set `HYPERMESH_CONTROL_PLANE_URL`
   to this plane's edge and set `HYPERMESH_TENANT_ID`. The agent heartbeats
   about every 30 seconds, keeps one WireGuard peer, and runs inference in a
   container that is reachable through that peer. The install walkthrough is
   `docs/first-install-guide.md` in that repository. `hypermesh-host inspect`
   can fingerprint other hardware. Enrollment and certification stay on the
   two classes above.
4. Run [hypermesh-bench](https://github.com/hyperme-sh/hypermesh-bench) on a
   host you are measuring. The harness pins the model file by hash, runs a
   sustained load at the default 30W profile (`nvpmodel` id 2 on AGX Orin
   64GB), and writes tokens per second only when it measured them. The first
   model in the harness is Llama 3.1 8B Instruct Q4_K_M. A certification
   result is a scorecard that includes those measured rates.
5. Install Visor release tag
   [v0.1.0](https://github.com/hyperme-sh/hypermesh-visor/releases/tag/v0.1.0)
   from
   [hypermesh-visor](https://github.com/hyperme-sh/hypermesh-visor) and run
   it as the logged-in user. TCP stays closed unless `--tcp` or
   `HYPERMESH_TCP=1` selects a loopback port. The companion starts from a
   graphical login. Current packages are Linux.
6. Conductor's package version is 0.1.0. No release tag is published, so
   build that version and serve it on loopback. `examples/endpoints.json` listens
   on `127.0.0.1:8787`. `listen` must be a loopback address. Each tier names
   `provider` (`openai`, `anthropic`, or `openai-compatible`), `base_url`, and
   `model`. `auth: passthrough` forwards the caller's `Authorization` header
   to an OpenAI-compatible destination, or `x-api-key` to Anthropic. Ordinary
   calls go straight to that provider with the caller's own key. Keys are not
   written into the endpoints file or the journal.

   ```sh
   go build -trimpath -ldflags '-s -w' -o conductor ./cmd/conductor
   ./conductor serve --config examples/endpoints.json --journal runs/journal.jsonl
   ```

   The journal directory must exist before `serve`. An organization setting
   that forces every call through the gateway is **planned for v1**. Until
   then, set a tier's `base_url` to the organization's gateway when that tier
   should use a Hypermesh lease.
7. Install `controlplane-sdk` 0.2 (package version 0.2.0) when another
   program calls the edge. The
   generated clients are Python, TypeScript, Kotlin, and Swift. Keycloak
   sign-in and the `X-Api-Key` / `X-Tenant-ID` headers are the hand-written
   examples under `sdk/auth`.

Back up each service's PostgreSQL database, including the contract authority,
Keycloak's data directory, and each host's state directory
(`/var/lib/hypermesh` by default), which holds
the device credential and the WireGuard key at mode `0600`. Scrape Prometheus
text from auth-service and api-keys-service on `METRICS_PORT` (default 9100)
and from the host agent on port 9464. A packaged backup job and a packaged
dashboard are **planned for v1**.

## Full enterprise

The typical deployment, with a highly available control plane, organization
single sign-on, gateway policy, AIuditor, Conductor, Visor, hosts,
monitoring, and backups.

### What runs

| Piece | Today | Planned for v1 |
|---|---|---|
| Keycloak realm and brokers | Yes. One Keycloak, reconciled by [controlplane-keycloak](https://github.com/hyperme-sh/controlplane-keycloak). | Packaged highly available Keycloak. |
| auth, user, acl, api-keys, edge | Yes. One process each, PostgreSQL underneath. | Packaged highly available replicas. |
| Gateway | Yes, one process. Run control, caller sessions, ticket cache and WireGuard peers are in memory, so a second replica does not see them; run one gateway per plane for now. | Stateless replicas with pause and drain state in plane PostgreSQL so every replica sees it ([gateway#109](https://github.com/hyperme-sh/gateway/issues/109)). Pending implementation. |
| Hosts and bench | Yes. [hypermesh-host](https://github.com/hyperme-sh/hypermesh-host), [hypermesh-bench](https://github.com/hyperme-sh/hypermesh-bench). | |
| Visor and CLI | Yes, on each person's Linux desktop. | |
| Conductor | Yes, loopback, caller key, direct to the configured provider. | Organization setting that sends every call through the gateway. |
| AIuditor | Conductor and the gateway already have a policy hop. | Service install, request-retention control, and SOC 2 license package. |
| Accounting selector | Contract authority and `SettlementPort`. | Internal ledger, `none`, or an external billing adapter, with crypto receipts. |
| Monitoring | Prometheus ports and gateway usage posts. | Packaged dashboards. |
| Backups | Operator backups of the databases and host state listed below. | Packaged backup jobs. |
| Product service | Edge upstream `CPEDGE_HYPERMESH_SERVICE_URL`. | Public image and install. |

```mermaid
flowchart TB
  subgraph desks [Desktops]
    visor[Visor]
    conductor[Conductor]
    cli[CLI]
  end
  subgraph plane [Control plane]
    kc[Keycloak]
    edge[Edge]
    svc[auth user acl api-keys]
    pg[(PostgreSQL)]
  end
  subgraph data [Data plane]
    gw[Gateway]
    hosts[Hosts]
    bench[Bench]
  end
  auditor["AIuditor planned for v1"]
  providers[Provider APIs]
  metrics[Metrics scrape]
  backups[Operator backups]

  cli --> edge
  cli --> gw
  conductor --> providers
  conductor -.-> gw
  conductor --> auditor
  gw -.-> auditor
  edge --> svc
  svc --> kc
  svc --> pg
  gw --> hosts
  bench --> hosts
  svc --> metrics
  hosts --> metrics
  pg --> backups
  kc --> backups
```

### Dependencies

Everything in the typical list, plus:

- PostgreSQL run with the same availability setup the organization uses for
  other production databases. The control-plane processes store their data
  there. Spanopticon's generated Kubernetes manifest is one Deployment, a
  ClusterIP Service, and a default-deny NetworkPolicy. It creates no ingress,
  no volume, and no load balancer. A chart that runs multiple control-plane
  replicas is **planned for v1**.
- The gateway's UDP listener (default port 51820 in the gateway README) on
  every gateway machine, and a distinct overlay prefix per plane.
- AIuditor's database when that install ships. **Planned for v1.**

### Identity and single sign-on

Use the typical Keycloak steps. Brokers are `microsoft`, `github`, and
`google`. Access tokens in the realm declaration last 300 seconds.
`hypermesh-native` keeps its own session caps: 30 minutes idle and 10 hours
maximum.
Interactive clients require the age-confirmation timestamp the realm's terms
action stores. Accounts classified `account_type=service` skip that page.

Set `OIDC_REQUIRE_MFA=true` on auth-service when a Keycloak token must carry
`amr` of `otp`, `mfa`, `totp`, or `webauthn`. API-key sessions and
tenant-session JWTs skip that check. Tenant sessions last 15 minutes and are
minted by `POST /auth/switch-tenant` after membership checks.

### Gateway

Run at least one gateway per
[hypermesh-gateway](https://github.com/hyperme-sh/gateway).
`HYPERMESH_SAFETY_SCREENING` defaults to `on` and screens chat on both doors.
Set it to `off` only when this deployment should not screen. When organization
policy requires an approval, the IR door files that approval at
`AIUDITOR_SERVICE_URL`. Receipts for that door stay on the gateway
(`HYPERMESH_DATA_DIR`).

Ticket signing and verification are
[hypermesh-ticket](https://github.com/hyperme-sh/hypermesh-ticket). Tickets
are signed with Ed25519. The plane reads its signing key from the file named by
`HYPERMESH_TICKET_ED25519_PRIVATE_KEY_FILE`. Each gateway gets only the public
key, `HYPERMESH_TICKET_ED25519_PUBLIC_KEY`, and cannot mint tickets. The
gateway credential `hm_gw_…` is a different secret. The gateway uses it to
pull tickets.

### AIuditor

AIuditor is open source, with an enterprise license and SOC 2 support
available. On an AIuditor the organization runs itself, request retention is
an optional enterprise policy. The operator's data stays in that deployment
and is not sent to Fyber.

The service install is **planned for v1**. These calls exist now:

| Caller | Setting | Behavior |
|---|---|---|
| [Conductor](https://github.com/hyperme-sh/conductor/blob/main/docs/aiuditor.md) | `aiuditor.mode` | `stub` (default) decides in process from an optional rules file. An empty file allows the request. `http` POSTs the envelope to `aiuditor.url`. |
| Conductor | `aiuditor.fail_closed` | Default `true`. The HTTP hop must succeed before Conductor calls the provider. |
| [Gateway](https://github.com/hyperme-sh/gateway) | `HYPERMESH_SAFETY_SCREENING` | `on` or `off`. Default `on`. |
| Gateway | `AIUDITOR_SERVICE_URL` | Approval target for a request the IR door classifies as requiring a person. |

Conductor removes `authorization`, `proxy-authorization`, `x-api-key`,
`cookie`, and `set-cookie` before the hop. The journal stores token counts,
tier, model id, and latency. Prompt bodies and API keys stay out of the
journal. The response action is `allow`, `deny`, or `modify`. `deny` is
HTTP 403, and the provider call is skipped.

### Conductor and Visor

Conductor stays on the desktop. Ordinary model calls use the caller's key and
the tier `base_url`. Forcing every call through the gateway is an opt-in
organization setting **planned for v1**.

Visor stays on the desktop with that person. It is the local session daemon
in [hypermesh-visor](https://github.com/hyperme-sh/hypermesh-visor): view,
watch, listen, mouse, and type. Tool calls are approved or denied, then
logged by server, tool, decision, and outcome.

Execution profiles, durable runs, and token budgets inside Conductor are
**planned for v1**.

### Hosts

Enroll hosts into this plane with the typical host steps. The agent, the
WireGuard peer, the bench harness, and the ticket verifier are in the public
repositories now. The product service that issues a ticket when a lease
becomes active is **planned for v1**.

### Monitoring

Scrape:

| Source | Port | Where it is documented |
|---|---|---|
| auth-service | `METRICS_PORT`, default 9100 | [auth-service](https://github.com/hyperme-sh/auth-service) |
| api-keys-service | `METRICS_PORT`, default 9100 | [api-keys-service](https://github.com/hyperme-sh/api-keys-service) |
| Host agent | 9464 on the WireGuard address, or loopback when the tunnel is down | [hypermesh-host](https://github.com/hyperme-sh/hypermesh-host) |

The gateway posts byte and handshake counters to
`POST /api/v1/hypermesh/gateway/metrics`. Event-log depth is
`delivery_counts_sync` in
[controlplane-events](https://github.com/hyperme-sh/controlplane-events):
pending-or-claimed deliveries, and dead deliveries. Packaged dashboards are
**planned for v1**.

### Backups

Back up:

- The PostgreSQL databases owned by Auth, User, ACL, API Keys, and the contract
  authority, including each service's event log where applicable.
- Keycloak's data.
- Gateway `HYPERMESH_DATA_DIR` when IR receipts are enabled, and
  `HYPERMESH_HISTORY_DATABASE_URL` when saved-history retention is configured
  on the gateway.
- Each host state directory, including `device.json` and the WireGuard private
  key.
- Conductor journal files on each desktop that must keep them.

Restore the contract authority's PostgreSQL database from a consistent backup. If it
is missing or corrupt, restore it before serving fulfillments. Packaged
backup jobs are **planned for v1**.

### Accounting

Use the [self-hosted accounting](#self-hosted-accounting) section. Internal
token and hour accounting is the default. The selector (`internal ledger`,
`none`, external billing adapter, crypto receipt) is **planned for v1**.

## Related pages

- [Planes and deployment](planes.md)
- [Control plane API](control-plane.md)
- [Inference gateway](inference-gateway.md)
- [Hosts](hosts.md)
- [Build a compatible operator](operator-protocol.md)
- [Spanopticon architecture](https://github.com/hyperme-sh/spanopticon/blob/main/docs/architecture.md)
- [Generate a deployment](https://github.com/hyperme-sh/spanopticon/blob/main/docs/deployment.md)

Hypermesh is a trademark of Fyber Labs.
