# Checking organization isolation at startup

The scheduled TEST scenario uses one synthetic person with several
organizations. It checks that switching organizations changes which API keys
the person can see, while a marketplace listing and lease still belong to
the same person. A second login with the same email must never inherit the
first person's access.

## Preparation

1. [Auth](https://github.com/hyperme-sh/auth-service/blob/main/docs/features/startup-owner.md)
   binds the declared identity and obtains an organization-scoped session.
2. [API Keys](https://github.com/hyperme-sh/api-keys-service/blob/main/docs/features/api-keys.md)
   delegates to [Plane's key owner](https://github.com/hyperme-sh/plane/blob/main/docs/features/api-keys.md).
   The deployment keeps the disposable renter secret in a dedicated vault
   slot. The public fixture carries just the key ID and prefix.
3. [Marketplace](https://github.com/hyperme-sh/marketplace-service/blob/main/docs/features/plane-listings.md)
   requests a private free listing from [Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/marketplace-listings.md).
   Repeat the request with the same identity, listing fields and UUID
   `Idempotency-Key` to recover the original listing.
4. [Plane lease preparation](https://github.com/hyperme-sh/plane/blob/main/docs/features/startup-lease.md)
   records an ended lease for the selected catalog entry. This exercises
   history reads without a purchase or host allocation.
   [Gateway](https://github.com/hyperme-sh/gateway/blob/main/docs/features/startup-key-discovery.md) requires
   separate active routing data for the selected and foreign catalog entries.

Organization key discovery is separate from tenant-wide key discovery.
The TEST Gateway must validate the key with Plane and match the organization
to the ticket before granting access.

## Checking borrowed host capacity

Before requesting a TEST lease, the
[deployment workflow](https://github.com/FyberLabs/infra/blob/main/docs/features/startup-consumers.md#check-borrowed-test-hosts-before-activation)
asks [Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/startup-capacity.md)
to check each declared host against both catalog entries. Plane reads the
current TEST inventory without reserving a device. Host operators control
enrollment and whether a host offers capacity. A candidate for one model
may lack certification for the other.

To verify inference, the synthetic organization needs a no-billing contract
and a current Plane ticket. A request from Visor through Conductor and
Gateway must produce a response on the borrowed host. Check the foreign
model independently under its own active tenant before testing that Gateway
hides it from the first organization. Keep the inactive tenant for denial
checks. Renew the fixtures only within their agreed lifetime and revoke
tickets and release leases when rebuilding TEST.

## TEST Host assignment and registration

An operator first verifies the designated Host account and its existing
active user record. The operator then confirms the
[Plane assignment](https://github.com/hyperme-sh/plane/blob/main/docs/features/host-setup.md)
in an interactive session. That transaction assigns Host membership and
binds the primary organization. It cannot create the account or enroll a
machine. A conflicting binding stops the assignment.

During registration, Plane asks
[User](https://github.com/hyperme-sh/user-service/blob/main/docs/features/plane-startup.md)
whether an active ban applies. User reads the current ban records through
Plane. Each direction uses its own service credential. Registration stops
if either service cannot confirm the decision.

The [scheduled integration check](https://github.com/hyperme-sh/spanopticon/blob/main/docs/features/startup-owner-transport.md)
runs the same registration authority check in a read-only transaction.
Success confirms the owner can proceed to enrollment. The operator still
enrolls the machine and approves the registration. Capacity and catalog
verification follow separately.

## Scheduled verification

[Spanopticon](https://github.com/hyperme-sh/spanopticon/blob/main/startup/consumer_nightly.py)
reads the declared IDs after deployment. It verifies the renter, seller and
organization on the returned records and checks that a foreign tenant selection
is refused. Gateway must expose the selected model and hide the foreign one.
Missing targets block the scenario. The integration run never creates substitute
records.

This scenario is under development as part of [HM-018](../planning/roadmap.md).

## AI and TURN service dependencies

The following contracts describe the planned TEST integrations. Neither API
participates in the scheduled organization check above.

- [AI Service](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/plane.md)
  checks the tenant, model permission and current billing organization.
  [Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-persistence.md)
  reserves tokens and records measured usage for the original request UUID.
  A retry can recover a recorded completion. It cannot start another model call
  when the first call's outcome is unknown. Plane sends usage events from its
  outbox. Operator grants keep model tokens separate from lease milliseconds.
- [TURN allocation](https://github.com/hyperme-sh/turn/blob/main/docs/features/browser-allocation.md)
  verifies browser grants locally. For a product key, it asks
  [Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/api-keys.md)
  to confirm an active organization renter key for that tenant. Gateway exchange
  tokens require service purpose. Machine allocations wait for a
  committed Events receipt. The credential API and the UDP relay run separately.

Both services use HTTP for persistence. Starting either service requires no
service-owned database or migration step.
