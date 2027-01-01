# Organization membership

This [HM-041](../planning/roadmap.md) handoff is in progress.
[User](https://github.com/hyperme-sh/user-service/blob/main/docs/features/organization-directory.md)
authenticates callers, verifies tenant selection and checks current authority.
[Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/organization-memberships.md)
owns the membership rows used by discovery, administrator changes and purchase checks.

## Changing a grant

User sends the verified administrator subject, tenant, organization and target
user to Plane. Plane locks actor and target profiles in a consistent order and
rechecks administrator authority and bans. The target must have an active
tenant profile and platform identity to receive a grant. An organization
administrator needs broader authority to invite a person already assigned
elsewhere. Two invitations for one person serialize on the target profile.

## Reading and revoking

Membership role and purchase permission are independent. A billing request
without an organization needs an unambiguous current purchase grant.
Revocation disables only the selected membership. The administrator list
retains disabled records, while discovery and permission checks exclude them.
A failed directory lookup cannot authorize a request.

The [isolated verification scenario](https://github.com/hyperme-sh/spanopticon/blob/main/docs/features/membership-consistency.md)
compares discovery and authority before a grant, after the grant and after
revocation. Full User remains outside staged TEST during migration.
