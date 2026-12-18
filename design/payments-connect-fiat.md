# Payments: Stripe Connect only, fiat only

Status: draft 0.3 (pricing decisions recorded 2026-11-27; Connect-only decision recorded 2026-11-30)
Date: 2026-11-27
Parent: [public-bundle/payments.md](../public-bundle/payments.md).
Decisions: [2026-11-27 design locks](../decisions/2026-11-27-v0-design-locks.md), decisions 1 (fiat only), 12 (no payout planner) and 15 (fees and pricing), and the [2026-11-30 Connect-only decision](../decisions/2026-11-30-connect-only-payments.md), which removes Stripe Checkout and the monthly Connect fee estimate.

This page describes how money moves at launch, lists every Stripe fee in that
flow with who pays it, and records the pricing decisions of 2026-11-27. It replaces the stablecoin fee table and the counsel
charge-model drafts that used to sit in [payments.md](../payments.md). Fee
figures are Stripe's US list prices, checked on 2026-11-27 from the pages linked
in each row. They are not account-specific or negotiated rates. Recheck them
before a price is published, and reconcile against the fees Stripe actually
charges once the account is live.

## Flow

1. **Renter pays.** The renter pays in USD by credit card through Stripe
   Connect's card payment flow. There is no Stripe Checkout and no Checkout
   Session. Fyber Labs TN LLC sells the lease. The lease price, the platform
   fee and any sales tax are shown as separate lines before payment
   ([pricing decisions](#pricing-decisions-2026-11-27)).
2. **Sales tax.** Before payment, payment-service stores a snapshot of the
   renter's billing address. The standalone Stripe Tax API calculates sales tax
   from that snapshot in every US state where the law requires Fyber to collect
   it, and records it; sales tax is its own line
   ([tax.md, standalone Stripe flow](../tax.md#standalone-stripe-flow),
   [Stripe Tax pricing](https://stripe.com/tax/pricing)). There is no Checkout
   automatic tax. The CPA confirms tax codes, sourcing and which states require
   collection.
3. **Lease runs.** The lease runs its certification windows. Nothing is paid to
   the host while a window is open.
4. **Host transfer.** When a window completes green, payment-service creates a
   Stripe Connect transfer of the host's share to the host's connected account.
   The transfer creates the host entitlement (`fiat_bank`). Fyber keeps its
   take (12% hourly, 18% certified per-token, by gross-up) and the platform
   fee in its own balance.
5. **Bank payout.** The host's Stripe balance is paid to the host's bank on the
   Connect payout schedule of the connected account, set to weekly. A host may
   choose to skip a payout or take it later. There is no other schedule and no
   minimum. Connect fees are taken from the payout itself (decision 4 below).
   Hypermesh does not plan, batch or send bank payouts
   ([decision 12](../decisions/2026-11-27-v0-design-locks.md#12-no-payment-payout-planner)).

The counsel sign-off record for the launch funds flow is
[the 2026-11-25 funds-flow decision](../decisions/2026-11-25-hypermesh-connect-funds-flow.md),
also listed in the [external decision register](../external-decision-register.md).
That record is not edited and remains the counsel sign-off. Its "card checkout
through Stripe" wording means a card payment through Stripe Connect's card
payment flow, not Stripe Checkout. Fyber Labs TN LLC sells the lease, as that
record states. The
[2026-11-30 Connect-only decision](../decisions/2026-11-30-connect-only-payments.md)
removes Stripe Checkout from the flow. The provider, tax and
production rollout checks stay with their owners, and the production rollout is
tracked in [Infra #3616](https://github.com/FyberLabs/infra/issues/3616). The
platform fee and the surcharge questions below are pricing and card-rule
questions, not a change to the funds flow; the platform fee still goes to counsel
for the one check listed under decision 1.

## Packaged Spanopticon

Packaged and self-hosted Spanopticon ships only a bundled fake payment system.
It has no Stripe, Connect or Checkout path and moves no real money. Payment
verification for packaged installs comes later and needs its own design.

## Host payout schedule

Hosts are Accounts v2 recipients, so the platform sets the schedule with the
Balance Settings API on each connected account (`POST /v1/balance_settings` with
the `Stripe-Account` header): `payments.payouts.schedule.interval` set to
`weekly` with `payments.payouts.schedule.weekly_payout_days`. Settlement delay is
set separately, under `payments.settlement_timing.delay_days_override`, only
where needed. A platform can change a
connected account's schedule only when it owns fraud and dispute liability for
that account or has platform controls
([manage payout schedule](https://docs.stripe.com/connect/manage-payout-schedule)).
Hosts use recipient accounts with the platform holding that liability, so the
platform sets the schedule. Payouts are weekly. A host may choose to skip a
payout or take it later. There is no other schedule and no minimum.

### No $5 payout floor

The earlier plan paid hosts weekly only when the accrued amount reached $5.
Stripe has no setting for that, so the floor is dropped. Hosts are paid weekly,
whatever the amount. A host may still skip a payout or take it later.

- Stripe's own minimum payout is the lowest amount its banking partners support,
  typically one base unit of the local currency (one cent in the US). A balance
  below that stays on the account until it grows
  ([payouts, minimum payout amounts](https://docs.stripe.com/payouts#minimum-payout-amounts)).
- The payout schedule has no minimum amount field
  ([manage payout schedule](https://docs.stripe.com/connect/manage-payout-schedule)).
- Stripe's minimum balance for automatic payouts (public preview,
  `payments.payouts.minimum_balance_by_currency` on the Balance Settings API,
  settable per connected account) keeps that amount on the account and pays out
  only what is above it. Set to $5, it would hold $5 of every host's earnings
  back for good rather than wait until $5 had built up, so it does not implement
  the floor
  ([minimum balances for automatic payouts](https://docs.stripe.com/payouts/minimum-balances-for-automatic-payouts),
  [changelog 2025-09-30](https://docs.stripe.com/changelog/clover/2025-09-30/minimum-balance-by-currency-on-balance-settings)).

A floor would mean going back to manual payouts sent by the payment service,
which decision 12 removed. Weekly payouts are accepted even for small balances
(decision 7 below). Each one costs the per-payout Connect fee, which is taken
from the payout itself (decision 4). A payout is sent only when the host's
available balance covers that fee and Stripe's own minimum payout amount;
otherwise the balance stays on the account until a later weekly payout can.

## Refunds

Failure refunds are decided and unchanged ([public payments, failure refunds](../public-bundle/payments.md#failure-refunds)):

- A time-based lease of 15 minutes or more that fails after more than 30% of the
  paid time was used refunds the unused share. If 30% or less was used, the
  renter gets a full refund.
- A lease under 15 minutes that fails is refunded in full.
- Per-1,000-token charges do not use the time schedule.

How refunds move:

- The failure refund applies to the lease price and the platform fee in the
  same proportion. Sales tax on the refunded part is reversed through the Stripe
  Tax API ([tax.md](../tax.md#standalone-stripe-flow)).
- The refund is made on Fyber's charge, so it comes out of Fyber's Stripe
  balance. Card refunds carry no refund fee under standard pricing, but Stripe
  does not return the original processing, Connect or currency conversion fees
  ([Stripe pricing FAQ](https://stripe.com/pricing),
  [refunded payment fees](https://support.stripe.com/questions/understanding-fees-for-refunded-payments)).
  Fyber absorbs those retained fees, with no reserve for them (decision 6). The
  renter's refund is never reduced to recover them.
- A failure normally happens before the window turns green, so no transfer has
  been made for it yet. Where a host transfer was already made, a refund does not
  touch it. Fyber reverses the transfer itself, which works only while the host's
  balance covers it
  ([separate charges and transfers](https://docs.stripe.com/connect/separate-charges-and-transfers)).
- Mismatch refunds (a payment from someone other than the verified payer) keep
  their own admission limit as built: at most two or $50 of potential automatic
  mismatch refunds per person per UTC day, with the third routed to operators
  ([payments.md](../payments.md#host-payment-contention-implementation)). That
  limit does not apply to failure refunds.

## Fees

Fee figures are Stripe's US list prices. "Platform fee" is the renter fee line
set in decision 1 below.

| Fee | Stripe US list price | When it applies | Who pays | Source |
| --- | --- | --- | --- | --- |
| Card processing, domestic | 2.9% + 30¢ per successful charge | Every renter charge | Renter, in the platform fee | [Stripe pricing](https://stripe.com/pricing) |
| International card | +1.5% | Card issued outside the US | Renter, as an allowance in the platform fee for every renter (decision 2) | [Stripe pricing](https://stripe.com/pricing) |
| Currency conversion | +1% | Only when the charge currency must be converted. Charges are USD and settle in USD, so none is expected at launch | Not expected | [Stripe pricing](https://stripe.com/pricing) |
| Manually entered card | +0.5% | Keyed card entry. The renter payment flow does not use it | Not expected | [Stripe pricing](https://stripe.com/pricing) |
| Sales tax | State and local rate | Every US state where the law requires Fyber to collect | Renter, separate line | [tax.md](../tax.md) |
| Stripe Tax, Tax Basic, API integration | 50¢ per transaction where registered, including 10 calculation calls; 5¢ per calculation call above 10 | Charges in states that require collection, where Fyber registers, through the standalone Tax API the design uses | Renter, in the platform fee (decision 3) | [Stripe Tax pricing](https://stripe.com/tax/pricing) |
| Stripe Tax, Tax Complete | From $90 per month, 1-year contract | Not used for now (decision 3) | Not used | [Stripe Tax pricing](https://stripe.com/tax/pricing) |
| Connect active account | $2 per host per month in which a payout is sent | Each host paid that month | Host earnings, taken from the payout itself (decision 4) | [Connect pricing](https://stripe.com/connect/pricing) |
| Connect payout | 0.25% + 25¢ per payout | Each weekly bank payout | Host earnings, taken from the payout itself (decision 4) | [Connect pricing](https://stripe.com/connect/pricing) |
| Cross-border payout | From 0.25% of payout volume | Hosts outside the US. Launch hosts are US only | Not expected | [Connect pricing](https://stripe.com/connect/pricing), [cross-border payouts](https://docs.stripe.com/connect/cross-border-payouts) |
| Instant Payouts | 1% of payout volume | Not offered at launch | Not expected | [Connect pricing](https://stripe.com/connect/pricing) |
| 1099 forms | $2.99 per IRS e-file, $1.49 per state e-file, $2.99 per mailed form | Hosts who need a form | Fyber (decision 5) | [Connect pricing](https://stripe.com/connect/pricing), [tax.md](../tax.md) |
| Dispute received | $15.00 per dispute, plus network fees in rare cases | Each card dispute | Fyber. Stripe does not let Connect platforms pass dispute fees to connected accounts, and no renter dispute fee is adopted (decision 6) | [Stripe pricing](https://stripe.com/pricing) |
| Dispute countered | $15.00, returned if the dispute is won | Each dispute answered manually | Fyber | [Stripe pricing](https://stripe.com/pricing) |
| Dispute appealed | $15.00, not returned | Each appeal | Fyber | [Stripe pricing](https://stripe.com/pricing) |
| Refund | No refund fee for cards. Original fees are kept by Stripe | Each refund | Fyber absorbs the kept fees, with no reserve (decision 6) | [Stripe pricing](https://stripe.com/pricing), [refunded payment fees](https://support.stripe.com/questions/understanding-fees-for-refunded-payments) |

Transfers from Fyber's balance to a connected account carry no listed fee of
their own on the Connect pricing page; Connect charges for active accounts and
payouts instead.

### Gaps

These were not confirmed from Stripe's public pages and are left out of the
table. Confirm them from the account's fee schedule before pricing depends on
them.

- Radar fraud screening on renter charges: no price confirmed for this account.
- Stripe Tax registration and filing fees outside the US.
- Card network fees on disputes ("in rare cases").
- Any negotiated or custom pricing.
- Mastercard's US surcharge rules: Mastercard's public page did not load from
  here. Visa's rules require a Visa surcharge to match the terms of any other
  card brand that limits surcharging (Visa Rules 5.5.1.6), so Mastercard,
  American Express and Discover rules would all matter if surcharging were
  adopted. It is not adopted (decision 1).

## What Stripe and the card networks allow

Checked 2026-11-27. This is a reading of published rules for product design, not
legal advice; counsel confirms the one point marked below.

### Separate card-fee lines are only partly allowed

A line that passes the card processing fee to the renter is a credit card
surcharge: a fee added "for using a particular form of payment"
([Visa U.S. merchant surcharge Q&A](https://usa.visa.com/dam/VCOM/global/support-legal/documents/merchant-surcharging-qa-for-web.pdf)).
For a US merchant it is allowed only within all of these limits:

- **Credit cards only.** Debit and prepaid cards cannot be surcharged, even when
  a debit card runs as credit ([Visa Q&A](https://usa.visa.com/dam/VCOM/global/support-legal/documents/merchant-surcharging-qa-for-web.pdf)).
  Stripe's surcharging feature is available in the US for credit cards only
  ([Stripe, collect surcharges](https://docs.stripe.com/payments/cards/surcharge)).
- **Cap.** At most 3%, and no more than the merchant's cost of acceptance (Visa
  Rules 5.5.1.8, [Visa Core Rules and Visa Product and Service Rules, 24 October 2026](https://usa.visa.com/dam/VCOM/download/about-visa/visa-rules-public.pdf)).
  Stripe's fixed 30¢ is more than 3% of any charge under $10, so a surcharge
  could not recover it on short leases.
- **Same rate for every card of the brand.** A brand-level surcharge must be the
  same for all Visa credit cards regardless of the card's issuer (Visa Rules
  5.5.1.7).
- **Notice and disclosure.** 30 days' written notice to the acquirer (Visa Rules
  5.5.1.5); disclosure on the first page that names accepted card brands and on
  the page where the card is charged, with the amount or percentage, a statement that only credit
  transactions are surcharged, and a statement that it is not more than the
  merchant discount rate (Visa Rules 5.5.1.9). Stripe adds that the surcharge
  must be shown before purchase, the cardholder must be able to cancel or pick
  another method, it must appear as its own line on the payment confirmation, and a refund must
  return the surcharge in full or pro rata
  ([Stripe, collect surcharges](https://docs.stripe.com/payments/cards/surcharge)).
- **State law.** Visa lists Connecticut, Maine, Massachusetts and Oklahoma as
  states that prohibit or limit surcharging
  ([Visa, merchant surcharging considerations](https://usa.visa.com/content/dam/VCOM/global/support-legal/documents/merchant-surcharging-considerations-and-requirements.pdf)).
  Stripe makes the merchant responsible for any state, card network or legal
  limit and for fines from getting it wrong ([Stripe, collect surcharges](https://docs.stripe.com/payments/cards/surcharge)).
- **Integration.** Stripe's surcharging is a PaymentIntents API feature on the
  `2026-03-25.preview` API version, set per payment once the card is known
  ([Stripe, collect surcharges](https://docs.stripe.com/payments/cards/surcharge)).
  Surcharging is not adopted.

Visa's other named fees do not fit either. A convenience fee cannot be charged by
a merchant that operates only card-absent, and must be for an alternative payment
channel, not for card acceptance (Visa Rules 5.5.2.1). A Visa "Service Fee" is
limited to listed government and education merchant categories (Visa Rules
5.5.3.1).

Connect fees are not a cost of card acceptance and come out of host earnings
(decision 4), so they are not shown to the renter at all.

### An international-card charge is not allowed

Charging 1.5% more only on non-US cards would be a surcharge that varies by the
card's issuer. Visa requires a brand-level surcharge to be the same for every
Visa credit card "regardless of the Card's Issuer", and a product-level one to be
the same for a product type regardless of issuer (Visa Rules 5.5.1.7). It would
also have to skip foreign debit and prepaid cards and stay within the 3% cap.

The card's country is still readable: `card.country` on the PaymentMethod (the
issuing country, a two-letter code) and `payment_method_details.card.country` on
the charge ([PaymentMethod object](https://docs.stripe.com/api/payment_methods/object)).
It is used only to measure the share of non-US cards that sets the international
allowance in decision 2, never to price one renter's charge.

### A renter dispute fee is not clearly allowed

No Stripe page or card network rule checked here permits charging a cardholder a
fee for filing a dispute. Stripe's pricing treats dispute fees as the merchant's
cost and bars passing them to connected accounts
([Stripe pricing](https://stripe.com/pricing)). Visa's dispute guide for
merchants describes a dispute as the cardholder's request to their bank and
offers no merchant fee on it
([Visa dispute management guide](https://usa.visa.com/dam/VCOM/global/support-legal/documents/merchants-dispute-management-guidelines.pdf)).
Collecting such a fee would need a new card charge the renter authorizes, which
the renter could dispute in turn. It is not adopted (decision 6), and the docs and
terms must not say a $15 dispute fee is charged.

## Pricing decisions (2026-11-27)

1. **One disclosed platform fee.** Separate card-fee lines are only partly
   allowed (see above), so processing costs are bundled into one renter fee line,
   the **platform fee**. It is charged on every lease charge whatever the card,
   is not described as a card, convenience, surcharge or Visa service fee, and is
   shown before payment as its own line with the all-in total. California's
   hidden-fees law requires the listed price to include every mandatory fee other
   than government taxes, so wherever a price is shown, the total with the
   platform fee is shown too
   ([California Attorney General, SB 478](https://oag.ca.gov/hiddenfees)). It
   covers the card fee on the whole charge, the international allowance and the
   Stripe Tax fee. Counsel confirms that a fee charged on every lease, when card
   is the only payment method, is not treated as a surcharge.
2. **International cards.** Charging only non-US cards is not allowed (see
   above), so the 1.5% is folded into the platform fee as an allowance:
   `0.015 × s`, where `s` is the measured share of non-US cards on settled
   charges, read from `card.country`.
3. **Stripe Tax.** The standalone Tax API (Tax Basic), not Tax Complete. Its 50¢
   per recorded transaction is passed to the renter inside the platform fee, and
   sales tax is its own line.
4. **Connect fees.** The $2 active-account fee and the 0.25% + 25¢ payout fee
   are passed to the host at payout and collected from that payout, so the
   host receives the net amount. They leave the renter's price. Stripe bills
   the platform for these fees on ordinary weekly payouts; they are not
   automatically subtracted from the host's bank payout. If Stripe can list
   and take them on the payout, they are listed as separate lines; otherwise
   payment-service collects the same amounts from that payout as Fyber's own
   flat fee plus percentage. payment-service does not send the bank payout
   and does not deduct the fee from a later transfer. The Stripe operation
   that collects the fee from that payout is chosen in the payment-service
   implementation
   ([Connect-only decision](../decisions/2026-11-30-connect-only-payments.md)).
   Fyber absorbs only the 1099 processing fee.
5. **1099 fees.** Fyber pays them for now, out of its take. They are decoupled
   from payouts.
6. **No reserve.** No reserve for disputes or retained refund fees for now; Fyber
   absorbs them from its take. A renter dispute fee is not adopted (see above).
   Known risk accepted with this decision: once live Connect transfers are on, a
   renter and host could collude on a green lease, let the weekly payout empty
   the host's balance, then dispute the charge; the transfer reversal fails when
   the balance is short, and Fyber carries the principal and fees. Live transfers
   are default-off today. Revisit a reserve, a hold through the dispute window or
   a per-host exposure cap before they are turned on.
7. **Small payouts.** Weekly payouts are accepted even for small balances.

## Pricing math

Per lease charge, with `H_host` the hourly host reference, `lease_hours` the
hours the charge covers (0.25 for a 15-minute chunk; for per-token charges the
reference hours from the token conversion), `take` 0.12 hourly or 0.18 per-token, `tax_rate` the
sales-tax rate from the Tax API (0 where no state requires collection), `s` the non-US card share, and
`tax_fee` 0.50 where tax is calculated and 0 otherwise:

```
host_amount   = H_host × lease_hours                 # host entitlement for the charge
compute_price = host_amount / (1 - take)             # lease price line; take by gross-up
card_pct      = 0.029 + 0.015 × s
platform_fee  = (card_pct × compute_price × (1 + tax_rate) + 0.30 + tax_fee)
                / (1 - card_pct)                     # round up to the cent
sales_tax     = tax_rate × compute_price             # own line; every state that requires collection
renter_total  = compute_price + platform_fee + sales_tax

host_transfer = host_amount

# Taken from the payout itself when the weekly payout is sent, per host:
payout_fee    = 0.0025 × payout_amount + 0.25
                + 2.00 if this is the host's first payout of the month
# Listed as separate lines if Stripe allows; otherwise bundled into
# Fyber's own flat fee plus percentage.
# A payout is sent only when payout_amount covers payout_fee and
# Stripe's own minimum payout amount; otherwise the balance stays
# until a later weekly payout can.
net_payout    = payout_amount − payout_fee
```

`platform_fee` is the amount that makes Stripe's card fee on `renter_total`
equal the fee itself, so Fyber's take and the host share are untouched by card
costs. It is computed per charge because the 30¢ and 50¢ are per charge. Whether
the platform fee is itself taxable is a CPA question in [tax.md](../tax.md); if
it is, add its tax to `sales_tax` and use `(1 + tax_rate)` on the whole
pre-tax amount. The Connect fee is taken from the payout itself; there is no
monthly hours or payout-count estimate, no forecast setting, and no later
deduction from a transfer. A payout is sent only when the host's available
balance covers that fee and Stripe's own minimum payout amount; otherwise the
balance stays on the account until a later weekly payout can. Fyber absorbs
only the 1099 processing fee. Disputes and kept refund fees come out of Fyber's
take, as already decided.

The worked example is in [payments.md, Approved pricing math](../payments.md#approved-pricing-math).
Wiring the platform fee and Connect fees taken from the payout into the pricing
engine and payment-service, and removing the Checkout code, is code work outside
this docs change.

## Sources

Checked 2026-11-27.

- [Stripe pricing](https://stripe.com/pricing)
- [Connect pricing](https://stripe.com/connect/pricing)
- [Stripe Tax pricing](https://stripe.com/tax/pricing)
- [Stripe, collect surcharges](https://docs.stripe.com/payments/cards/surcharge)
- [Stripe PaymentMethod object](https://docs.stripe.com/api/payment_methods/object)
- [Refunded payment fees](https://support.stripe.com/questions/understanding-fees-for-refunded-payments)
- [Separate charges and transfers](https://docs.stripe.com/connect/separate-charges-and-transfers)
- [Manage payout schedule](https://docs.stripe.com/connect/manage-payout-schedule)
- [Connect webhooks](https://docs.stripe.com/connect/webhooks)
- [Payouts, minimum payout amounts](https://docs.stripe.com/payouts#minimum-payout-amounts)
- [Minimum balances for automatic payouts](https://docs.stripe.com/payouts/minimum-balances-for-automatic-payouts)
- [Changelog, minimum balance by currency](https://docs.stripe.com/changelog/clover/2025-09-30/minimum-balance-by-currency-on-balance-settings)
- [Cross-border payouts](https://docs.stripe.com/connect/cross-border-payouts)
- [Visa Core Rules and Visa Product and Service Rules, 24 October 2026](https://usa.visa.com/dam/VCOM/download/about-visa/visa-rules-public.pdf), sections 5.5.1.5 to 5.5.1.9, 5.5.2.1 and 5.5.3.1
- [Visa U.S. merchant surcharge Q&A](https://usa.visa.com/dam/VCOM/global/support-legal/documents/merchant-surcharging-qa-for-web.pdf)
- [Visa, merchant surcharging considerations and requirements](https://usa.visa.com/content/dam/VCOM/global/support-legal/documents/merchant-surcharging-considerations-and-requirements.pdf)
- [Visa dispute management guide for merchants](https://usa.visa.com/dam/VCOM/global/support-legal/documents/merchants-dispute-management-guidelines.pdf)
- [California Attorney General, SB 478 hidden fees](https://oag.ca.gov/hiddenfees)
