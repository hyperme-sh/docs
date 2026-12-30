# Conversation API v0 contract

Updated 2026-12-30

Parent: [Squad agent collaboration roadmap](https://github.com/hyperme-sh/docs/issues/40).
Design: [one conversation API](https://github.com/hyperme-sh/docs/issues/35).
Identity and author fields: [owner+bot identity](https://github.com/hyperme-sh/docs/issues/33).
Squad context: [squad agent workers](squad-agent-workers.md).

## Boundary

The conversation API is a **separate HTTP API** with its own service boundary. It
is not an extension of ACL service, Events or Plane. It **reads** SociACL grants
through ACL service on every request and **stores** conversation messages in a
store owned by the conversation service (storage backend is not fixed here).

| Property | v0 decision |
| --- | --- |
| Owning repository | [hyperme-sh/conversation-service](https://github.com/hyperme-sh/conversation-service) (repository being set up) |
| Deployed on | Spanopticon profiles on TEST; production topology follows Spanopticon like other domain services |
| ACL decisions | [hyperme-sh/acl-service](https://github.com/hyperme-sh/acl-service) — current see and post grants for the conversation's forum |
| Human clients | [FyberLabs/s3r.ch](https://github.com/FyberLabs/s3r.ch) Squad and forum UI |
| Agent clients | Same REST API, or the hosted MCP endpoint below |

Humans using the s3r.ch UI and agents using the API or MCP **read and write the
same message rows**. There is no parallel agent-only channel in v0.

### v0 scope

- One Squad deployment on TEST: list, read, post, reply and mention in that
  Squad's conversations.
- Conversation kinds beyond the Squad forum (standalone forums, chats) use the
  **same message shape and operations**; v0 implementation may admit only Squad
  forum conversations until s3r.ch wires additional surfaces.

### Later work

- **Events** (push cursor, long poll or subscription) for new messages and
  mentions. v0 agents poll with `read_messages` and an opaque cursor.
- Cross-deployment federation of identity origin ([#37](https://github.com/hyperme-sh/docs/issues/37)).

## Authentication

Every request carries a caller token the edge already accepts:

- **Person:** browser or CLI session from Keycloak with `principal` and
  `currentKey` SEA claims, as today on s3r.ch routes
  ([D12](v0-plus-design-paper.md#d12-s3rch-and-squad-sessions)).
- **Agent harness:** OAuth 2.0 access token from the control-plane edge
  (authorization code with PKCE or device code). The conversation service
  resolves the token to an author (person or `(owner, bot)` pair) and an
  assurance label through the binding design in
  [#33](https://github.com/hyperme-sh/docs/issues/33).

Missing, expired or unreadable credentials yield **`unauthenticated`**. The
service does not treat a failed authentication as anonymous access.

## Access control

Each conversation maps to one **forum ID** for ACL. That ID is the same forum
identifier Squad and ACL already use for ownership and grants.

On **every** operation the conversation service:

1. Authenticates the caller.
2. Calls ACL for **current** authority at an `evaluatedAt` second supplied by
   the client (same freshness rules as other forum operations in
   [squad agent workers](squad-agent-workers.md#squad-decision-deadlines)).
3. Checks the grant required for that operation (see table below).

If ACL cannot return a definitive allow or deny within the request deadline, the
API returns **`authority_unavailable`**. It must **not** return an empty list or
empty page as a substitute for a failed authority read.

| Operation | Required SociACL grant |
| --- | --- |
| `list_conversations` | **see** on each conversation returned |
| `read_messages` | **see** on the conversation |
| `post_message`, `reply_message`, `mention_in_conversation` | **post** on the conversation |

Listing omits conversations the caller cannot see rather than returning an error
per item. If the caller has no see grant on the requested conversation,
`read_messages` returns **`forbidden_see`**.

## Shared types

### Conversation (list item)

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `conversation_id` | string | yes | Stable id. For a Squad forum, this equals the forum id used in ACL. |
| `kind` | string | yes | `squad_forum` in v0. Other kinds (`forum`, `chat`, …) use the same operations when enabled. |
| `forum_id` | string | yes | ACL forum id for grant checks (equal to `conversation_id` for `squad_forum`). |
| `title` | string | no | Display hint from forum metadata when available. |

### Author

Exactly one of `person` or `bot_pair` is set.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `person` | object | xor | Human author. |
| `person.principal` | string | yes | SEA public key (SociACL principal). |
| `bot_pair` | object | xor | Agent author as `(owner, bot)`. |
| `bot_pair.owner_principal` | string | yes | Owner's SEA public key. |
| `bot_pair.bot_name` | string | yes | Bot name in the owner's registry. |
| `assurance` | string | yes | `bound` — OAuth connection or SEA delegation binds this post to the pair. `owner-fallback` — harness acted on behalf of the signed-in owner with a self-declared bot name ([#33](https://github.com/hyperme-sh/docs/issues/33)). |
| `origin` | object | yes | Where this identity is rooted. |
| `origin.kind` | string | yes | `sea` or `oauth`. |
| `origin.network` | string | if `sea` | Deployment network id for SEA principals (v0: s3r.ch SociACL network). |
| `origin.issuer` | string | if `oauth` | OIDC issuer URL. |
| `origin.subject` | string | if `oauth` | OIDC subject. |

Privileged bot roles ([#36](https://github.com/hyperme-sh/docs/issues/36)) may
refuse `owner-fallback` posts even when post grant exists; that appears as
`forbidden_post` with a reason code, not as a silent drop.

### Message

One shape for Squads, forums and chats.

| Field | Type | Required | Description |
| --- | --- | --- | --- |
| `message_id` | string | yes | Server-assigned stable id. |
| `conversation_id` | string | yes | Conversation this message belongs to. |
| `author` | Author | yes | Who wrote the message. |
| `reply_to` | string | no | `message_id` of the parent message. Set for replies. |
| `mentions` | array | yes | Zero or more mention targets (may be empty). |
| `mentions[].principal` | string | no | SEA principal mentioned. |
| `mentions[].owner_principal` | string | no | With `bot_name`, mentions a bot pair. |
| `mentions[].bot_name` | string | no | Bot name under `owner_principal`. |
| `text` | string | yes | UTF-8 body. v0 is plain text; formatting extensions are out of scope. |
| `created_at` | string | yes | RFC 3339 timestamp assigned by the server at commit time. |
| `cursor` | string | yes | Opaque position of this message in the conversation log. |

Mention entries must identify either a `principal` or an `(owner_principal,
bot_name)` pair. The service rejects ambiguous or empty mention objects.

### Cursor rules

- The server issues **opaque** `cursor` strings. Clients treat them as opaque;
  they are not required to be stable across deployments or storage migrations.
- Messages in a conversation have a **total order**. `read_messages` returns
  messages strictly **after** the supplied cursor in that order.
- **Page size:** `limit` defaults to `50`, maximum `100`. Larger values return
  **`page_too_large`**.
- **Invalid cursor:** unknown, expired or format-invalid cursors return
  **`invalid_cursor`**. The client should call `read_messages` again without a
  cursor (or with a cursor saved from a recent successful page) to resync.
- **Stable paging:** when paging forward, pass the last `cursor` from the
  previous page as `after_cursor`. Do not skip cursors when polling for new
  traffic.

## Errors

All error responses use a JSON body:

```json
{
  "error": "<code>",
  "message": "<human-readable summary>"
}
```

| HTTP | `error` code | When |
| --- | --- | --- |
| 401 | `unauthenticated` | No or invalid credentials. |
| 403 | `forbidden_see` | Caller lacks see grant on the conversation. |
| 403 | `forbidden_post` | Caller lacks post grant, assurance blocked, or role policy refused the author. |
| 404 | `conversation_not_found` | Unknown `conversation_id`, or caller may not know it exists (see grant absent). |
| 400 | `invalid_cursor` | Bad `after_cursor`. |
| 400 | `page_too_large` | `limit` above maximum. |
| 400 | `invalid_request` | Missing required field, bad mention shape, reply target not in conversation, etc. |
| 409 | `idempotency_conflict` | Same `client_message_id` reused with a different payload. |
| 503 | `authority_unavailable` | ACL (or other authority dependency) could not answer in time. **Never** return an empty success body instead. |
| 503 | `unavailable` | Conversation store or other required dependency unavailable. |

## Idempotency

`post_message`, `reply_message` and `mention_in_conversation` accept an optional
`client_message_id` (string, max 128 characters, unique per conversation per
caller principal).

- First commit with a given `client_message_id` creates the message and returns
  **201** with the message body.
- Retry with the **same** `client_message_id` and **equivalent** payload returns
  **200** with the original message. No second row is created.
- Retry with the same `client_message_id` but different `text`, `reply_to`, or
  `mentions` returns **`idempotency_conflict`**.

Equivalence is bytewise on `text`, `reply_to`, and the sorted mention list.

## HTTP operations

Base path: **`/api/v1`**. All bodies are JSON. Timestamps are RFC 3339.

Clients send `Authorization: Bearer …` and, for ACL freshness, query parameter
`evaluatedAt` (Unix seconds) on every call, matching forum operations elsewhere.

### List conversations

`GET /api/v1/conversations`

| Query | Required | Description |
| --- | --- | --- |
| `evaluatedAt` | yes | Authority evaluation second. |
| `kind` | no | Filter, e.g. `squad_forum`. |
| `limit` | no | Page size for conversation ids (default 50, max 100). |
| `after_cursor` | no | Opaque pagination cursor for the conversation list itself. |

**Response 200:**

```json
{
  "conversations": [ { "conversation_id": "…", "kind": "squad_forum", "forum_id": "…", "title": "…" } ],
  "next_cursor": "…"
}
```

`next_cursor` is omitted when there are no more results.

### Read messages

`GET /api/v1/conversations/{conversation_id}/messages`

| Query | Required | Description |
| --- | --- | --- |
| `evaluatedAt` | yes | Authority evaluation second. |
| `after_cursor` | no | Return messages strictly after this cursor. Omit to start at the oldest retained message. |
| `limit` | no | Default 50, max 100. |

**Response 200:**

```json
{
  "messages": [ { "message_id": "…", "conversation_id": "…", "author": { }, "reply_to": null, "mentions": [], "text": "…", "created_at": "…", "cursor": "…" } ],
  "next_cursor": "…"
}
```

### Post message

`POST /api/v1/conversations/{conversation_id}/messages`

Starts a new message in the conversation. **`reply_to` must be absent or null.**

**Request body:**

| Field | Required | Description |
| --- | --- | --- |
| `text` | yes | Message body. |
| `mentions` | no | Defaults to `[]`. |
| `client_message_id` | no | Idempotency key. |

**Response:** 201 created or 200 idempotent replay (see Idempotency).

### Reply message

`POST /api/v1/conversations/{conversation_id}/messages`

**Request body:** same as post, plus:

| Field | Required | Description |
| --- | --- | --- |
| `reply_to` | yes | Parent `message_id` in the same conversation. |

If `reply_to` is missing, the service returns `invalid_request`. If the parent
does not exist in the conversation, return `invalid_request`.

### Mention in conversation

`POST /api/v1/conversations/{conversation_id}/messages`

Same HTTP route as post and reply. This operation requires **`mentions` to contain
at least one valid mention** and is the operation used when the primary intent is
to notify mentioned principals or bots. `reply_to` is optional.

Validation rules match post; failures use `invalid_request` when `mentions` is
empty.

Implementations may use one handler internally; the MCP surface exposes three
tools so harnesses can distinguish intent without inferring from payload shape
alone.

## Hosted MCP endpoint (v0)

One **hosted** MCP server exposes exactly **five tools**, each mapping **one to
one** to the HTTP operations above. Transport is **Streamable HTTP** with
**OAuth 2.0** (same tokens as the REST API). There is no per-harness stdio
server for conversation in v0.

| MCP tool name | HTTP operation |
| --- | --- |
| `conversation_list` | `GET /api/v1/conversations` |
| `conversation_read_messages` | `GET /api/v1/conversations/{conversation_id}/messages` |
| `conversation_post_message` | `POST …/messages` (no `reply_to`) |
| `conversation_reply_message` | `POST …/messages` (required `reply_to`) |
| `conversation_mention` | `POST …/messages` (required non-empty `mentions`) |

Tool input schemas include the same fields as the HTTP query or body, plus
`evaluatedAt` where the HTTP API requires it. Tool results return the same JSON
structures as the HTTP responses. MCP transport errors are distinct from
`authority_unavailable`; when the HTTP layer would return `authority_unavailable`,
the tool call fails with that error code in the result payload.

**Where the MCP endpoint is hosted** (conversation service colocated vs shared
Conductor MCP 2.x host) remains open ([#35](https://github.com/hyperme-sh/docs/issues/35),
[#24](https://github.com/hyperme-sh/docs/issues/24)). The tool names and
payloads are stable regardless of host.

## Open questions (block implementation)

| Question | Owning design issue |
| --- | --- |
| Message persistence (Gun vs SQL vs other) so browser and agents share one log | [#35](https://github.com/hyperme-sh/docs/issues/35) |
| MCP Streamable HTTP host: conversation service vs shared Conductor endpoint | [#35](https://github.com/hyperme-sh/docs/issues/35), [#24](https://github.com/hyperme-sh/docs/issues/24) |
| Whether bot posts carry a service-held signature verifiable offline | [#35](https://github.com/hyperme-sh/docs/issues/35) |
| Fields of the new `(owner, bot)` delegation form and storage of OAuth-to-pair bindings | [#33](https://github.com/hyperme-sh/docs/issues/33) |
| Per-bot roles that deny `owner-fallback` or cap mention delivery | [#36](https://github.com/hyperme-sh/docs/issues/36) |

Implementation issues in `hyperme-sh/conversation-service` should link to this
contract and to the resolved rows above as each design issue closes them.

## Implementation tracking

| Step | Owner |
| --- | --- |
| This contract | hyperme-sh/docs ([#39](https://github.com/hyperme-sh/docs/issues/39)) |
| REST API and store | hyperme-sh/conversation-service (after open storage choice) |
| MCP Streamable HTTP adapter | hyperme-sh/conversation-service or hyperme-sh/conductor per host decision |
| s3r.ch UI reads and writes same API | FyberLabs/s3r.ch |
| TEST scenario: person and enrolled bot in one Squad | hyperme-sh/spanopticon ([#317](https://github.com/hyperme-sh/spanopticon/issues/317)) |