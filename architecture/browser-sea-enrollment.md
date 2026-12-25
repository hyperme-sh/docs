# Browser sign-in and SEA enrollment

[HM-007](../planning/roadmap.md) separates authentication of a person from
proof that the browser controls a signing key. Signing in gives the browser
an OIDC session. It grants no permission to publish graph records.

1. The [s3r.ch client](https://github.com/FyberLabs/s3r.ch/blob/master/docs/features/static-client.md)
   uses S256 PKCE, verifies the ID token and returns to the same registered
   path. Both forms of each non-root sign-in path are registered.
2. For an account without signing claims, [Auth](https://github.com/hyperme-sh/auth-service/blob/main/docs/features/sea-enrollment.md)
   checks the configured issuer, enrollment audience, client, account
   status and MFA policy. It derives an account identifier from the
   tenant, issuer, client and subject.
3. [Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/sea-enrollment.md)
   issues a short-lived challenge. The browser keeps its private keys in
   local IndexedDB. It signs the account, challenge and public key together.
   Auth checks the signature, and Plane consumes the challenge and records
   the public key in one transaction. A stale challenge or different key
   cannot replace an enrollment.
4. The browser enables signing after it verifies the response. Existing
   identity claims remain subject to the signing-key checks. Enrollment
   gives no new tenant membership, role or device recovery authority.

A different device without the private key cannot enroll over the original.
Clearing site data can make the identity inaccessible. Recovery and key
rotation require a separate verified operation.

The [Spanopticon contract](https://github.com/hyperme-sh/spanopticon/blob/main/docs/s3rch-interfaces.md)
defines the messages. TEST checks first sign-in on both `/forum` and
`/forum/` using separate accounts. A successful token exchange by itself
does not establish that enrollment or signing works.
