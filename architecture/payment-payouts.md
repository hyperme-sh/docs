# Host payout history

A host manager can request a page of payout summaries from
`GET /api/v1/payments/payouts` in the staged Payment service.
[Payment](https://github.com/hyperme-sh/payment-service/blob/main/docs/features/payment-history.md)
checks the browser session and asks Plane for the current host management
decision on every request. The decision supplies the host organization.
A query parameter cannot select a different organization.

[Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/payment-history.md)
filters billing records by tenant and host organization before ordering
them by billing record ID. The first page starts at offset zero and contains
up to 100 records by default. Each request accepts a limit from 1 to 500.
Payment checks the scope and pagination on the returned page before sending
a response with `Cache-Control: no-store`.

An empty page means the scoped query found no more records at that offset.
A missing session returns 401. A manager who loses access receives 403.
Conflicting journal identities return 409. If the authority is unavailable
or the returned page has the wrong scope, Payment returns 503.

The [scheduled check](https://github.com/hyperme-sh/spanopticon/blob/main/docs/features/payment-history.md)
checks anonymous denial at Payment and a separate scoped read through Plane.
It can pass with an empty page. It does not exercise a signed-in manager or
move funds. Transfer dispatch and reconciliation remain separate from this
read path under [HM-041](../planning/roadmap.md).
