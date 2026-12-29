# Operator directory and audit

The full User service handles operator HTTP requests. Plane verifies the
signed tenant session, checks the current network grant and bans, and
owns the database transaction. A successful console read cannot authorize
a later edit. Plane checks authority again when the edit runs.

The [User routes](https://github.com/hyperme-sh/user-service/blob/main/docs/features/operator-directory.md)
and [Plane operations](https://github.com/hyperme-sh/plane/blob/main/docs/features/operator-directory.md)
describe the individual requests and responses.

| Operator request | What Plane commits |
| --- | --- |
| Change a role or group membership | The edit and its audit row. A membership change also enqueues an event. |
| Clear a model preference | Removal of the top-level `model_name` key and an audit row, preserving other preferences. |
| Soft-delete a user | Deactivation, deletion time and audit row. The response reports the existing ban status. |
| Record a temporary device or contract action | An audit row only. The request neither executes the action nor changes bans. |

## Actions involving another service

**Password reset.** User first asks Plane to verify the target and email.
The private reset authority independently checks the binding and asks the
identity provider to send the email. After confirmation, User asks Plane
to record a mail audit. If that audit fails, the provider may already have
sent the email. User returns 503, retains the process-local quota reservation
and does not resend. Check the provider outcome before retrying.

**Peer registration.** [User](https://github.com/hyperme-sh/user-service/blob/main/docs/features/operator-peers.md)
checks current authority before contacting the peer.
[Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/operator-peers.md)
checks it again before committing the peer record and audit together.
If the response is lost, list the tenant's peers before retrying the save.

These flows are part of [HM-041](../planning/roadmap.md). The full User
service still has database dependencies, including operator ban writes.
The [staged worker](https://github.com/hyperme-sh/user-service/blob/main/docs/features/plane-startup.md)
exposes a smaller set of routes.
