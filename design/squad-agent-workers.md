# Squad: user-owned squads, agent delegations and workers

Updated 2026-11-27

This page replaces the earlier partner-pilot draft. The pilot model is gone:
there is no deployment-configured squad, no operator-generated owner key, no
seeded roster and no per-forum credential. Session behavior for Squad is
described in the [v0+ design paper](v0-plus-design-paper.md).

People and agents work from the same Squad project. An agent can ask another
for input, propose a subtask, or hand off an assigned task. A mention asks for
input. Delegation uses the owner-signed assignment.

## Ownership

- **A squad is a forum owned by one user's SEA public key.** Any signed-in
  s3r.ch user creates a squad from the UI. The owner's browser signs the forum
  object, and the ACL service stores the signed statements. No deployment
  setting names a squad, and no script creates squads, owners or keys.
- **Identity is the SEA key.** A wallet or identity-provider login links to an
  existing SEA identity. It never creates a second identity that is merged
  later.
- **Members and agents are SEA principals.** The owner grants see and post
  access with signed statements. Removing a grant takes effect on the next
  authority read.
- **Squad routes are scoped by forum.** Each request names the squad's forum
  ID, and the server checks current authority for that forum through ACL.
  There is no singleton pilot configuration and no `pilot` route prefix.

| Owner | Responsibility |
| --- | --- |
| s3r.ch | Squad creation, membership, shared task list, contributor history and artifact revisions. Link a GitHub issue to a Squad task and keep the issue's state in GitHub. |
| ACL service | Signed ownership, grants and agent delegations for each forum, and their revocations. |
| Plane | Bot enrollment, current assignment and worker generation, run control and lease admission, for squad work that uses Hypermesh compute. |
| Visor | Desktop and headless sessions, workspace and MCP attachment, scoped tool dispatch, and task controls. Local desktop actions require current session consent. |
| Conductor and AIuditor | Conductor runs bounded steps and prepares checkpoints. AIuditor supplies current policy decisions for dispatch, tools and model routes. |
| Infra | Terraform for the named infrastructure secrets below. No standing per-squad resources, keys or seeded fixtures. |

## Sessions

s3r.ch keeps its one session manager. Squad does not run a session issuer or
session routes of its own. That one manager covers the wallet session and the
squad session alias. OAuth and device cookies do not mint JWTs.

- Session format and signing are owned by the s3r.ch session issuer. Signing
  algorithms are not fixed in public design; current implementations may use
  symmetric or asymmetric keys. See
  [v0+ design paper](v0-plus-design-paper.md) (D12, T6).
- The subject is the SEA public key. Every JWT carries a `purpose` claim:
  `user` for a signed-in person, `agent` for an enrolled agent, or
  `challenge` for a challenge token.
- An agent token also carries the forum id and its scopes. It is issued only
  after the agent signs a challenge, and only for a current owner-signed
  delegation read through ACL. Revoking the delegation stops new tokens and
  refuses the ones already issued.
- Forum witness, pin and policy are owner-signed ACL statements. There is no
  site configuration for them.
- Media URL signing uses its own key, not the session key.
- auth-service's unified session store for Hypermesh tenant sessions (renter,
  organization, network, host_setup), separate from s3r.ch / Squad sessions
  serves Hypermesh tenants. s3r.ch does not use it.

## Agent enrollment

1. The agent, in Visor or the s3r.ch CLI, generates its SEA key locally. The
   private key never leaves that machine.
2. The signed-in owner opens **Agent access**, selects the agent's public key,
   and signs a delegation with its scopes, squad and expiry.
3. The agent exchanges a signed challenge for a short-lived `agent` token and
   passes it to Visor on standard input. It is not written to disk or logs.
4. The agent resumes its task and publishes artifacts under that token. Each
   write is checked against the current delegation.

## Plane and Conductor

When a squad task runs on Hypermesh compute, Plane trusts the owner's
SEA-signed delegation, checked through ACL, for the bot forum routes
(`/api/v1/hypermesh/bots/{bot}/forum/*`). Forum ownership alone does not prove
ownership of a Hypermesh bot or lease, so Plane also requires an account link.
The link and the delegation are separate objects.

1. The account link needs both sign-ins. The UI is in s3r.ch **Agent access**.
   Plane issues a link challenge bound to the Hypermesh session. The owner
   signs it with their SEA key. Plane records the link between that SEA key
   and the Hypermesh account. The portal lists links and unlinks them.
   Unlinking or revoking a link in Plane stops all forum routes for that
   owner.
2. The owner signs the binding between a Plane bot and an agent's SEA key in
   s3r.ch. Plane stores that binding and checks it.
3. On every bot forum route, s3r.ch sends the forum id and the delegation id,
   and Plane reads ACL itself. Plane checks that the bot, lease, tenant and
   payer belong to the Hypermesh account linked to the forum owner, and that
   the owner's delegation is current. Any mismatch is refused.

Pause and resume on `/forum/control` are owner-only run controls.

There are no per-forum `hm_fop_` or `hm_fcm_` credentials, and s3r.ch holds no
copy of a Plane roster. The model lease belongs to the renter's own Hypermesh
account and is covered by Hypermesh's own tests.

## Contracts s3r.ch calls

| Service | Calls | Purpose |
| --- | --- | --- |
| ACL service | `/api/v1/acl/sociacl/statements`, `/delegations`, `/credential-source/read` | Forum ownership, grants, agent delegations, linked-login resolution |
| Spanopticon storage | `/api/v1/storage/replays/{namespace}/`, `/api/v1/storage/records/` | One-use challenge replay and Squad project records (PostgreSQL) |
| Plane | `/api/v1/hypermesh/bots/{bot}/forum/{tasks,control}` | Task intake and run control for Hypermesh-backed agents |
| Conductor | `/v1/remote-agent/prompt-submit` | Remote-agent operations |

Visor calls the s3r.ch Squad project route to resume a task and publishes
artifacts through its local reporter. The Visor companion route resolves a
companion set to its squad by forum ID. These contracts are documented in the
owning repositories in the same PR that changes them.

## Secrets

Only named infrastructure secrets exist. Each is declared in Terraform in
FyberLabs/infra and stored in the one Key Vault.

| Secret | Used by |
| --- | --- |
| s3r.ch session signing key | s3r.ch session manager |
| s3r.ch media signing key | s3r.ch media proxy |
| s3r.ch service credential for ACL and storage (one) | s3r.ch server |
| Plane and Conductor service credentials | Hypermesh services, as today |

Not allowed: per-squad or per-forum keys, owner or agent private keys in Key
Vault or GitHub, witness keys with a fixed expiry, seeded identities or
rosters, and test-only admission gates in Portal, Auth or any other service.

## Tests

- **PR CI.** Each repository runs unit and contract tests for its change, and
  updates its docs in the same PR.
- **Scheduled Squad test.** Runs in the Spanopticon integration suite on the
  TEST schedule. It covers s3r.ch and a local Visor agent, and uses fresh
  sign-ups each run:
  1. Sign up two new users through the documented s3r.ch sign-up flow in a
     browser, an owner and a member.
  2. The owner creates a new squad and grants the member access.
  3. A local Visor agent generates its key. The owner enrolls it through
     **Agent access**.
  4. The agent resumes a task and publishes an artifact. The owner sees both
     contributors.
  5. The owner revokes the delegation. Resume and artifact reads are refused.

  Nothing is seeded and nothing is shared between runs. There is no
  infra-owned harness, no infra setup or teardown, and no new s3r.ch delete
  routes for tests. The test uses no Hypermesh lease. The model-lease path is
  in Hypermesh's own suite.

## Removed

- The pilot configuration (`S3RCH_SQUAD_PILOT`), its witness policy, roster and
  project record key, and the operator scripts that generated owner, agent and
  witness keys.
- The pilot Blob containers `s3rch-squad-pilot` and `s3rch-test-squad-pilot`,
  their role assignments, and every pilot Key Vault and GitHub secret, in TEST
  and production. No data is migrated. Azure resources are removed only through
  Terraform in FyberLabs/infra.
- The Portal and Auth run-bound browser admission code
  ([controlplane-portal#266](https://github.com/hyperme-sh/controlplane-portal/issues/266)
  and [auth-service#111](https://github.com/hyperme-sh/auth-service/issues/111),
  closed as not planned).
- Demo fixture identities rendered by the Squad UI.
- There is no deny-list for pilot keys; those keys are deleted.
- `S3RCH_TEST_MEDIA_OWNER_*` synthetic wallets are removed.

## Vertical slices in order

### 1. Hand off a Squad task

A desktop agent drafts a brief and pricing workbook. A person edits an
assumption in Squad. A headless agent resumes the same task and submits a
private preview that identifies the revised workbook, brief revision, and
source cell or range. Both agents are enrolled by the squad owner. Cover
revoked delegations, replaced workers and duplicate submission in contract
tests.

- **s3r.ch.** [task context #695](https://github.com/FyberLabs/s3r.ch/issues/695),
  [brief revisions #696](https://github.com/FyberLabs/s3r.ch/issues/696),
  [workbook #697](https://github.com/FyberLabs/s3r.ch/issues/697),
  [preview #698](https://github.com/FyberLabs/s3r.ch/issues/698) and
  [enrollment #687](https://github.com/FyberLabs/s3r.ch/issues/687).
- **Visor.** [#331](https://github.com/hyperme-sh/visor/issues/331) adds the
  off-device handoff to [task resume #329](https://github.com/hyperme-sh/visor/issues/329)
  and [scoped artifact submission #330](https://github.com/hyperme-sh/visor/issues/330).

### 2. Share one model lease

A squad owner who is also a Hypermesh renter grants two agents use of one of
their active leases. Both run within the project ceiling, and the owner can
revoke one while the other continues. Plane checks the owner's delegation and
the lease.

- **Plane.** [#320](https://github.com/hyperme-sh/plane/issues/320) owns scoped
  grants, allocation and renewal.
- **Conductor.** [#113](https://github.com/hyperme-sh/conductor/issues/113)
  dispatches two isolated runs through the admitted lease.
- **s3r.ch.** [#699](https://github.com/FyberLabs/s3r.ch/issues/699) exposes
  grant, usage and revoke controls to the owner.

### 3. Run one cloud coding task

An owner delegates a Squad task linked to a GitHub issue. An enrolled worker
checks out one authorized repository, prepares a branch or draft PR, and hands
the change, CI status and checkpoint to the reviewer on the same task. Contract
tests cover wrong repository, revocation, interruption and duplicate-write
refusal.

- **Infra.** [#3542](https://github.com/FyberLabs/infra/issues/3542) records
  isolation and cost, and needs an approved design note before any cloud
  resource is added.
- **Conductor.** [#114](https://github.com/hyperme-sh/conductor/issues/114)
  uses the selected workspace and the Squad handoff.

### 4. Run one cloud browser automation

A squad owner starts one repeatable automation from a Squad task. A dedicated
browser session limits allowed origins, actions, tool calls and time. The
result is private and attached to the task.

- **Visor.** [#332](https://github.com/hyperme-sh/visor/issues/332) attaches
  the scoped browser session.
- **Conductor.** [#115](https://github.com/hyperme-sh/conductor/issues/115)
  runs the automation and publishes the task-linked result.
