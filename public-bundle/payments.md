# Payments

Hosted payments use Stripe Connect only. In v0, renters pay for a lease in USD
by credit card through Stripe Connect's card payment flow. There is no Stripe
Checkout. Fyber Labs TN LLC sells the lease. Hosts are paid in USD through
Stripe Connect to a bank account.

In v0, hosted payments are fiat only. The hosted network has no stablecoin,
USDC, wallet or onramp payment method, and hosts are not paid in crypto.
Every renter charge and every host payout is in USD. Hosted USDC is planned
later work and needs its own design. The crypto SDK is a separate planned
system for other networks.

Packaged and self-hosted Spanopticon includes only a bundled fake payment
system. It moves no real money and has no Stripe path.

When live payouts open, hosts earn USD payouts to a bank. That sentence does
not mean a given environment is paying out yet. The test plane and any Stripe
test-mode deployment do not pay hosts.

## Renter payment

Lease payment is a USD card payment through Stripe Connect's card payment
flow, created by the control plane's payment flow. There is no Stripe
Checkout page. Fyber Labs TN LLC sells the lease. The lease stays unpaid until
the payment succeeds. A refund is a Stripe refund of that payment in USD back
to the original payment method. Stripe keeps its processing fee on a refund.

## Host payouts

In v0, hosts are paid in USD only. A certification-green window creates a host entitlement. The payment service
sends a Stripe Connect transfer for that entitlement to the host's connected
account. The transfer is the entitlement. The bank payout is a separate,
later payout to the host's default USD bank.

Bank payouts follow the Stripe Connect payout schedule on the host's connected
account, set to weekly. A host may choose to skip a payout or take it later.
There is no other schedule and no minimum. Hypermesh does not plan, batch or
send bank payouts itself. Leases accrue onto the host's Stripe balance, and
Stripe pays it out on that schedule. There is no $5 floor: Stripe cannot set a
minimum payout amount on automatic payouts, so hosts are paid weekly whatever
the amount
([Stripe minimum payout amounts](https://docs.stripe.com/payouts#minimum-payout-amounts)).

Before each fiat transfer, the payment service reads the connected account: `stripe_transfers` active,
`payouts_enabled` true, no current or past-due payout requirements, no
pending payout verification, no payout-disabled reason, and a ready default
USD bank that still matches the bank frozen for that host. A missing or
unknown reading does not send the transfer or the payout.

| Enrollment method | Who can enroll | Destination |
|---|---|---|
| `fiat_bank` (the only method) | US individuals, sole proprietors, and companies in all 50 states, including New York and Hawaii | The enrolled account's ready default USD bank. |

Each enrollment stores one method, `fiat_bank`.

Certified routes create host entitlements. Full Model fallback pays the
upstream API and does not create a host payout.

## Take and quotes

Hourly Your Model leases use a 12% platform take. Certified per-token quotes
use 18%, including per-token work under a Full Model lease. Take is the
platform share of the pre-tax price, applied by gross-up. The control plane
settings are `HYPERMESH_TAKE_BPS_P1=1200` and `HYPERMESH_TAKE_BPS_P2=1800`.

The quote grosses up the host reference by that take to get the lease price.
A separate **platform fee** line covers card processing, an allowance for
international cards and the Stripe Tax fee, and sales tax is its own line where
the law requires it. Wherever a price is shown, the total with the platform
fee is shown too. Stripe Connect's account and payout fees come out of host
earnings, not the renter's price. Fees and who pays each are in
Fees below. The pricing concepts and the
formula are in [How Hypermesh works](product.md#pricing-concepts).

## Fees

Prices are Stripe's US list prices
([Stripe pricing](https://stripe.com/pricing),
[Connect pricing](https://stripe.com/connect/pricing),
[Stripe Tax pricing](https://stripe.com/tax/pricing)).

| Fee | Who pays |
| --- | --- |
| Card processing, 2.9% + 30¢ per charge | Renter, in the platform fee |
| International cards, 1.5% | Renter, as an allowance in the platform fee for every renter, set from the share of non-US cards |
| Stripe Tax, 50¢ per recorded transaction where tax is calculated | Renter, in the platform fee |
| Sales tax | Renter, its own line, in every US state where the law requires it |
| Connect, $2 per host per month with a payout and 0.25% + 25¢ per payout | Host earnings, taken from the payout itself |
| 1099 forms | Hypermesh |
| Disputes, $15 each, and Stripe fees kept on refunds | Hypermesh |

The platform fee is charged on every lease charge, whatever the card. It is
worked out per charge so that Stripe's card fee on
the whole total, tax included, is covered:

```text
platform_fee = ((0.029 + 0.015 × s) × lease_price × (1 + tax_rate) + 0.30 + tax_fee)
               / (1 - 0.029 - 0.015 × s)
```

`s` is the share of non-US cards, `tax_rate` the sales-tax rate where the law
requires it, and `tax_fee` 50¢ where tax is calculated. The fee is rounded up
to the cent. Hypermesh does not charge renters a dispute fee.

## Sales tax

Before payment, the payment service stores the renter's billing address. The
Stripe Tax API calculates sales tax from that address in every US state where
the law requires Hypermesh to collect it. Sales tax is its own line.

## Connect fees

Stripe Connect charges $2 per host for each month with a payout and 0.25% + 25¢
per payout. Those fees are passed to the host at payout and collected from that
payout, so the host receives the net amount. If Stripe can list and take
them on the payout, they are listed as separate lines; otherwise the same
amounts are collected from that payout as Fyber's own flat fee plus
percentage. A payout is sent only when the host's available balance covers
that fee and Stripe's own minimum payout amount; otherwise the balance stays
until a later weekly payout can. Fyber absorbs only the 1099 processing fee.
Hosts are not charged an estimated fee.

## When money moves

1. The renter pays the lease in USD by credit card through Stripe Connect's
   card payment flow. Stripe settles USD on the platform balance. The lease
   stays unpaid until that payment succeeds.
2. The lease starts only if the device is certification-green. Certified Full
   Model also requires a passing loaded-instance check.
3. When the window completes green, the Connect transfer creates the host
   entitlement. Stripe pays the host's balance to its bank on the Connect
   payout schedule.
4. A certification or instance-check failure mid-lease stops new work and
   settles under the refund rules below. A Full Model request may finish on
   fallback at the same minimum price. Fallback does not pay the host.
5. A dispute is settled from certification logs, or from the upstream receipt
   on fallback.

## Failure refunds

These rules apply when a host fails a health or instance check during a lease.
Every refund is a Stripe refund of the lease payment in USD, back to the
original payment method.

**Time-based leases of 15 minutes or longer.** Usage is the elapsed time
divided by the lease duration.

- More than 30% used: the renter is refunded the unused share. The host is
  owed for the delivered time.
- 30% used or less: the renter receives a full refund. The host is owed
  nothing.

A 60-minute lease that fails at minute 30 (50% used) refunds half and owes
the host 30 minutes. The same lease failing at minute 12 (20%) or minute 18
(exactly 30%) is a full refund and owes the host nothing.

**Time-based leases shorter than 15 minutes.** Full refund. The host is owed
nothing.

**Per-1,000-token charges.** A failed token meter does not use the time-based
refund schedule above.

**Renter cancellation.** A renter may withdraw an unpaid offer. A paid,
starting, or active lease runs until the reserved end, a host failure, or an
operator close. An operator close charges delivered minutes, refunds unused
time, and owes the host for delivered time.

Stripe keeps the original processing fee on the refund. The platform absorbs
that retained fee when the refund does not cover it. A failure refund covers
the platform fee in the same proportion as the lease price. The fee is not taken out
of the renter's unused-time refund, and it is not taken out of the host's
frozen floor. A full refund owes the host zero and leaves the original
processing cost with the platform.

## Integrate

Use Stripe test mode on the test plane. Create the lease payment through the
control plane's payment flow so the lease id and the catalog or class stay on
the same charge. A charge that bypasses that flow does not
start a lease.

Host onboarding is Stripe Connect for a USD bank, started from the
portal after the host organization exists. The operator-facing payout state is
the transfer id and, separately, the bank payout id. A successful transfer
records the entitlement. It is not yet the bank deposit.

## Customer billing history

In the staged Payment service, customers can list their own billing records
and open one by ID. The list and its total cover the signed-in customer in
the selected tenant. A record belonging to another customer or tenant looks
the same as a missing record. These reads do not initiate payments or refunds.

This migration (HM-041) covers records already held by Plane. An unavailable
history service returns an error instead of displaying an empty statement.
See the [Payment routes](https://github.com/hyperme-sh/payment-service/blob/main/docs/features/payment-history.md)
and [Plane read contract](https://github.com/hyperme-sh/plane/blob/main/docs/features/payment-history.md).

### Internal usage records

The staged [Payment API](https://github.com/hyperme-sh/payment-service/blob/main/docs/features/payment-history.md#internal-usage)
can record a quantity against an eligible commitment belonging to the signed-in
customer. This adds a history entry without charging a card or sending a Stripe
meter event. Provider metering requests return 503 before any record is written.

For example, if a request to record seven units times out, retry with the same
identifier and quantity. While the commitment remains eligible, the
[Plane operation](https://github.com/hyperme-sh/plane/blob/main/docs/features/payment-history.md#internal-usage)
returns the original entry. Changing the quantity under that identifier returns
409. Omitting the identifier creates a new entry on each request.
