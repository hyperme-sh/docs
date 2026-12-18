# Inference gateway

The gateway is the data plane in front of a host. The control plane assigns a
host to a gateway, records one WireGuard peer for that enrollment, and issues
a lease ticket on that peer. The gateway proxies authorized HTTPS to the host.
The host applies the peer it is given. The two do not negotiate.

Package `hypermesh-gateway-service` (current line 0.1.0) lives in
[hyperme-sh/hypermesh-gateway](https://github.com/hyperme-sh/hypermesh-gateway).
It is served beside the control-plane reverse proxy, not behind it. On the
test plane the chat host is `https://chat.test.hyperme.sh`.

## Roles

**Control plane.** Enrolls the host, sells the lease, assigns gateway, host,
peer, and ticket, records certification, and meters. It does not add a
WireGuard peer per lease, and it does not proxy tokens.

**Gateway.** Holds the gateway side of the host's WireGuard peer. Multiplexes
renter HTTPS onto that tunnel and proxies to `client_address:8080`. Pulls
tickets and the tunnel map over HTTPS with the `hm_gw_` service credential.
Posts readiness and tunnel metrics the same way. No standing session to the
control plane.

**Host.** One WireGuard peer. Applies the peer, starts and stops the inference
container, runs certification jobs. See [Hosts](hosts.md).

One peer per host enrollment, not per lease. The peer stays up across
`lease_start` and `lease_stop`. Chat requires a paid, active ticket. Revoke
the ticket on `lease_stop`, certification failure, or expiry. Keys, endpoint,
and `client_address` stay stable for that host on that gateway.

Customers call HTTPS. Hosts dial WireGuard out. No inbound port is required on
the host. The customer never receives a WireGuard key.

Phase 1 scale is one control plane and N gateways. Add gateway replicas before
splitting the control plane. Gateways are stateless replicas, not an
active/passive pair, and there is no failover controller. Pause and drain state
lives in plane PostgreSQL, so every replica sees the same state. A gateway keeps
no durable local state and no local databases. Saved chat history and
training-data stores are not part of the gateway before v1. A leased host stays a host. A machine becomes a
gateway only when an operator pins that role and the host owner accepts public
UDP, other tenants' tickets, and the bandwidth. Gateway private keys stay on
the gateway.

## Who may call chat

Send exactly one credential header, `Authorization` or `X-Api-Key`. A request
with both is rejected before authorization.

| Caller | Proof | Admission |
|---|---|---|
| Portal, CLI, or visor human | OIDC JWT, checked locally on the gateway from the plane's keys. | Plus a paid, active lease ticket. |
| Agent or script | API key (`Authorization: Bearer` or `X-Api-Key`). | Plus a paid, active lease ticket. |
| Review caller | Same credential styles, on the review route below. | Ticket purpose for that route. |

The gateway also requires posture before it forwards: ticket valid, host
certification green, WireGuard peer up, lease active. A revoked ticket, a
failed certification, or a down peer fails closed.

Host `device_secret` and the gateway service credential are not renter
credentials.

## Chat API

OpenAI-shaped completions:

| Method and path | Role |
|---|---|
| `GET /v1/models` | Models visible to that caller. An empty list with HTTP 200 means the key is valid and no lease is active. |
| `POST /v1/chat/completions` | Default chat for a paid lease. |
| `POST /v1/ir/chat/completions` | Separate review route. |
| `GET /v1/ir/receipts` | Receipts for that review route. |

The same paths are also mounted under `/api/v1/hypermesh-gateway` for
plane-local callers. Renter traffic uses the chat host and the unsuffixed
`/v1` paths.

```bash
curl -fsS https://chat.test.hyperme.sh/v1/chat/completions \
  -H "Authorization: Bearer $HYPERMESH_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "CATALOG_ID",
    "messages": [{"role": "user", "content": "hello"}]
  }'
```

`CATALOG_ID` comes from `GET /api/v1/hypermesh/catalog` on the control plane.
The gateway forwards the request to the host address on the lease ticket,
port 8080, path `/v1/chat/completions`.

Do not send renter chat to a control-plane completions URL. The control plane
grants the lease. The gateway carries the body.

## Prompt handling

Prompts do not touch the control plane or telemetry; default chat is not
stored. The one exception is a request that automated safety screening flags:
its text is recorded in the control plane for review.

The gateway screens each default-chat request in process before forwarding.
Screening defaults to on (`HYPERMESH_SAFETY_SCREENING=on`). A request that is
not flagged is not stored and is not copied into logs, metrics, or domain
events. A flagged request is recorded once on the control plane with its
category, classifier version, rule, time, account, lease, and the flagged
text, for operator review.

The shipped rules classifier covers four categories: child sexual abuse
material, credible self-harm, malware or intrusion tooling aimed at others,
and violent extremism. Child sexual abuse material is blocked and recorded.
The other three categories are recorded and allowed unless the matching
`HYPERMESH_SAFETY_ACTION_*` setting is `block`. If the classifier errors,
exceeds its time budget, or finds every worker busy, the default fail mode is
`open`: the gateway serves the request unscreened and logs the failure
without the text. On that path the child sexual abuse material patterns, and
the rules of any category set to `block`, still run inline. A match is blocked
and recorded. `HYPERMESH_SAFETY_FAIL_MODE=closed` refuses the request with
HTTP 503 when that inline pass also finds nothing. Neither fail mode stores
an unflagged body.

The gateway and the serving host process prompt text in plaintext. Host
certification records the machine, the image, and the loaded artifact. A host
operator who controls the box can read a prompt on that box. Screening and
certification are different mechanisms.

The review route `POST /v1/ir/chat/completions` is a separate door. Its
receipts (`GET /v1/ir/receipts`) export who called, why, what the classifier
left, the class, the decision (`allow`, `hold`, or `deny`), and the time.
Those receipts omit the prompt and the completion. The default-chat storage
sentence above is the default route. Receipts stay with that caller. They are
not product telemetry and they are not mixed into certification or payment
events.

Screening leaves ordinary prompt text unchanged on the way to the host. It
records or blocks the categories above. It does not redact the prompt.

## Gateway operations

Health for the process is `GET /api/v1/health/`. Version is `GET /version`.
OpenAPI is `GET /openapi.json`.

`GET /api/v1/hypermesh-gateway/ready` reports process health for a gateway
service credential. It does not contact leased hosts. One host being down
leaves `/ready` unchanged.

`GET /api/v1/hypermesh-gateway/leases/{lease_id}/completions-signal` checks
that one lease's completions path on port 8080. It does not send a chat
completion.

Develop and package checks, including the pinned Python and uv versions, are
in the [gateway README](https://github.com/hyperme-sh/hypermesh-gateway).
Real operation needs gateway credentials, ticket-signing trust, control-plane
access, and host networking. Test defaults keep WireGuard apply off. Do not
reuse test credentials on a plane that takes traffic.
