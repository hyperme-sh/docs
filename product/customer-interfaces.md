# Customer interfaces

Status: decided. 2026-08-27.
Updated: 2026-10-09. v0 payment is USD through Stripe; see [payments.md](../public-bundle/payments.md). The [stablecoin payment design](design/payments-usdc-onramp.md) is post-v0 and links the retired September 27 specification as history. 2026-09-26: CLI and visor login decided. See [design/agent-workspace.md](design/agent-workspace.md). Orchestrator / model credential path: [design/agent-login-flow.md](design/agent-login-flow.md).
Parent: [voice.md](voice.md), [router.md](router.md), [panopticon-control-plane.md](panopticon-control-plane.md)
Audience: the customer. A person and their tools.

One REST API. Three ways in. One auth plane.

One grant: Keycloak for humans, API key for agents, plus a paid ticket. A Hypermesh-only IdP or OIDC-per-request would put the control plane on chat. Agents use keys; they do not scrape.

## Surfaces

**REST** (`/api/v1/hypermesh` on the control plane, chat on the router). This is the product. Catalog, lease, usage, OpenAI-shaped completions. Humans and external agents both call it.

**CLI.** Thin client over that REST, for a person who lives in a terminal. Login is native-app OAuth against Panopticon Keycloak: loopback on an ephemeral port with PKCE, and device code when there is no browser. The refresh token lives in the OS keychain and is shared with the visor. There is no minted file key and no long-lived human API key. Scripts and other agents use an org API key. They do not open a browser.

**Panopticon portal.** Browser for humans: sign in, see leases, start a lease payment, mint an API key, host status. It calls the same REST after OIDC. Lease truth is the control plane. Org / group UI: [router-roadmap.md](router-roadmap.md).

**Marketing site** (hyperme.sh). Public story + pay entry: USD Stripe payments for leases ([payments.md](../public-bundle/payments.md)). The stablecoin payment method and its "Top up with card" onramp step are after v0. The test plane uses a Stripe sandbox payment until live payments work end to end. After pay, the site or the CLI talks to REST/router. Host IPs and a bot team page stay off the marketing site.

## Auth

| Who | How |
|---|---|
| Human in the portal | Existing Panopticon OIDC (Keycloak). Session cookie. Portal then calls REST as that user. |
| Human on the CLI or visor | Native-app OAuth against Panopticon Keycloak. Loopback ephemeral port + PKCE, device-code fallback. Refresh token in the OS keychain, shared by the CLI and the visor. No minted file key. No long-lived human API key. |
| Agent or script | API key from the existing api-keys service (tenant + org). Same key hits control plane and `chat.test.hyperme.sh` (or prod equivalent). |
| Paid work | Key is not enough. There must be a **paid** lease (USD Stripe payment at launch; Stripe sandbox on the test plane until live payments work end to end). Router refuses chat without it. |
| Host | `device_secret`. Host path. |
| Router | Service credential `hm_gw_`. Router path. |

Grant is Panopticon + Keycloak OIDC: catalog, lease payment, lease, enroll, portal login, and CLI/visor login. Chat completions are on the router. Portal humans: session cookie, then REST. The router validates that user JWT locally. CLI and visor humans present a session JWT from the keychain refresh token, and the router uses the same local check. Agents: API key. The portal still mints API keys for agents and scripts. Customers scale on HTTPS. Hosts scale on WireGuard. Scale and stability: [router.md](router.md). WireGuard keys stay off the CLI.

Wallet-direct (later) is a fourth door on the contracts. The cash path stays this file.

Shared wallet-door kit (proposed, later): [auth-kit.md](auth-kit.md).

How the visor orchestrator, leased models, and headless agents carry those credentials (and what never logs into an IdP): [design/agent-login-flow.md](design/agent-login-flow.md).

## Test slice

`api.test.hyperme.sh` — REST + portal API.
`chat.test.hyperme.sh` — renter completions via the Fyber router.
Portal login on the same test plane, same Keycloak.
The CLI talks to those two hosts with the keychain session. An agent script uses its API key.

The human product is REST, CLI, and the Panopticon portal. SSH and MHS stay later. A token stays out of the login flow.
