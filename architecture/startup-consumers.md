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

## Scheduled verification

[Spanopticon](https://github.com/hyperme-sh/spanopticon/blob/main/startup/consumer_nightly.py)
reads the declared IDs after deployment. It verifies the renter, seller and
organization on the returned records and checks that a foreign tenant selection
is refused. Gateway must expose the selected model and hide the foreign one.
Missing targets block the scenario. The nightly never creates substitute records.

This scenario is under development as part of [HM-018](../planning/roadmap.md).
