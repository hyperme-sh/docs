# Hosted payments use Stripe Connect only

Recorded November 30, 2026. Internal. Status: locked.

This decision supersedes every use of Stripe Checkout in
[decision 1 of the 2026-11-27 locks](2026-11-27-v0-design-locks.md#1-payments-are-fiat-only),
in the [fiat payments design](../design/payments-connect-fiat.md) and in the
pages that follow them. It also replaces the monthly Connect fee estimate in
those pages. Where another page disagrees, this page wins.

The [2026-11-25 funds-flow record](2026-11-25-hypermesh-connect-funds-flow.md)
is not edited and remains the counsel sign-off for the launch funds flow. Its
"card checkout through Stripe" wording means a card payment through Stripe
Connect's card payment flow. It does not mean Stripe Checkout. That record
states that Fyber Labs TN LLC sells the lease.

## Decisions

1. **Connect only.** Fyber's hosted payments run on Stripe Connect and nothing
   else. There is no Stripe Checkout anywhere: no Checkout Session, no hosted
   Checkout page, no Checkout automatic tax, and no Checkout setup or rollout
   step in any deployment. Fyber cannot legally use Checkout for leases. The
   earlier hosted USDC design was also Connect only, and a later hosted USDC
   design stays on Connect.
2. **Renter payment.** The renter pays in USD by credit card through Stripe
   Connect's card payment flow, on the lease's quote. The lease stays unpaid
   until the payment succeeds. Refunds go back to the card that paid.
3. **Host payment.** When a certification window completes green,
   payment-service sends the host's share as a Connect transfer to the host's
   connected account. Payouts are weekly. A host may choose to skip a payout
   or take it later. There is no other schedule and no minimum, as in
   [decision 12](2026-11-27-v0-design-locks.md#12-no-payment-payout-planner).
4. **Tax.** Before payment, payment-service stores a snapshot of the renter's
   billing address. The standalone Stripe Tax API calculates sales tax from that
   snapshot in every US state where the law requires Fyber to collect it.
   Collection is not limited to Tennessee or to the states where Fyber happens
   to be registered today: Stripe Tax calculates only where a registration is
   active, so Fyber registers in each state that requires collection before it
   charges renters there. A missing address or a failed calculation blocks the
   payment and never becomes zero tax. The CPA confirms product tax codes,
   sourcing and which states require collection.
5. **Connect fees at payout.** The $2 active-account fee and the 0.25% + 25¢
   payout fee are passed to the host at payout and collected from that payout,
   so the host receives the net amount. Stripe bills the platform for these
   fees on ordinary weekly payouts; they are not automatically subtracted from
   the host's bank payout. If Stripe can list and take them on the payout,
   they are listed as separate lines; otherwise payment-service collects the
   same amounts from that payout as Fyber's own flat fee plus percentage.
   payment-service does not send the bank payout and does not deduct the fee
   from a later transfer. The Stripe operation that collects the fee from that
   payout is chosen in the payment-service implementation. A payout is sent
   only when the host's available balance covers that fee and Stripe's own
   minimum payout amount; otherwise the balance stays on the account until a
   later weekly payout can. There is no monthly hours or payout-count estimate
   (`HYPERMESH_CONNECT_EXPECTED_HOURS_PER_MONTH`,
   `HYPERMESH_CONNECT_EXPECTED_PAYOUTS_PER_MONTH`). Those values were never
   approved. Fyber absorbs only the 1099 processing fee.
6. **Packaged Spanopticon.** Packaged and self-hosted Spanopticon ships only a
   bundled fake payment system. It has no Stripe, Connect or Checkout path and
   moves no real money. Payment verification for packaged installs comes later
   and needs its own design.

## Pages updated with this decision

- [Fiat payments design](../design/payments-connect-fiat.md)
- [v0 design locks, decisions 1 and 15](2026-11-27-v0-design-locks.md)
- [Payments](../payments.md), [tax](../tax.md) and
  [public payments](../public-bundle/payments.md)

## Implementation

Each owning repository removes its Checkout code and the forecast settings in
its own PR, with its own docs update, after this page merges.

- [hyperme-sh/payment-service#232](https://github.com/hyperme-sh/payment-service/issues/232):
  remove Checkout and the forecast settings, take each payout's actual Connect
  fee from the payout itself, and use Stripe Connect's card payment flow for
  the renter payment
- [FyberLabs/infra#4012](https://github.com/FyberLabs/infra/issues/4012):
  remove the Checkout config, rollout and nightly automatic tax check
