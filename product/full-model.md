# Full Model

Status: draft 0.2
Date: 2026-08-22
Parent: [product-design.md](product-design.md)
Capacity tables: [models.md](hardware-classes.md)
Money: [payments.md](../public-bundle/payments.md)
Pair: [your-model.md](your-model.md)

**Full Model** is product 2. You request a whole model. We run it. You do not bring a GGUF.

Public name: **Full Model**. Homepage noun stays off "catalog", "loaded-model lease", and "try Llama".

The other product is **Your Model** (BYOM): you bring the weights, we rent the box.

## What you buy

A request for a **full model**: named family or catalog id, enough of it to actually run (weights in memory or a public API that serves that model). Not a shard. Not "some tokens from a mystery mix."

We pick a route from an **acceptable set** we publish for that request. **Best price** among routes we are willing to sell. If none of our certified boxes can take it, we buy the run from a frontier or other public open model and charge you. That fallback is **not** certified Hypermesh iron.

Shaped like OpenRouter. We are not their brand. We can use them or a direct API as a backend. Their logo stays off the homepage unless there is a deal.

## Routes (in order of what we tell the renter)

1. **Certified Full Model.** Pinned artifact, soaked on a host-certification-green class, live instance check. This is the Hypermesh iron product. Certified per-token pricing uses platform take on the pre-tax price by gross-up; live quotes come from catalog configuration ([payments](../public-bundle/payments.md#take-and-quotes), [design paper](../design/v0-plus-design-paper.md#d16-platform-take-pricing-design)). A USD Connect transfer after a green window creates the host entitlement. Bank payout is weekly on the Connect schedule, with no minimum (`fiat_bank`). USDC host payouts are deferred until Stripe enables that environment for eligible hosts; see [host payouts](../public-bundle/payments.md#host-payouts). Tokens plus loaded-hour minimum.
2. **Best price in the acceptable set.** If two certified boxes, or certified vs a public API we listed as acceptable, the renter pays the cheaper qualified price. We do not charge more than that list price for the request.
3. **Fallback.** No certified instance is green, or the only certified price loses. We query a public API (open-weight hoster or frontier) that we listed as an acceptable substitute. Fyber Labs is still merchant of record. We pay upstream. The renter is not sent to another dashboard.

Route (3) is fallback; the receipt names which route ran.

## Acceptable set

A request is not "any 8B." It is a set we wrote down.

Example (not live until we pin it):

| Request | Acceptable |
|---|---|
| `llama-3.1-8b` | Our soaked `llama-3.1-8b-q4` on NX or AGX. Else a public Llama 3.1 8B Instruct we listed. |
| `whisper` | Our soaked whisper-small. Else a public Whisper we listed. |
| Frontier chat | No Hypermesh cert. Public frontier only. Still Full Model as the *product* (you asked for a whole model). Not a certified class. |

We own the set. Hosts do not add random substitutes. A host swapping the file fails the instance check and drops the certified route.

## Best price guarantee

For a given request we publish the acceptable routes and a price for each. The renter pays the **min** of those we can actually fulfill right now. If we fail mid-request on certified iron, unused remainder refunds; we may finish on fallback at that same min price, not a surprise frontier invoice.

We do not promise "cheaper than every API on earth." We promise cheapest among **our** live acceptable set.

## First motion

A Full Model request that prefers the AGX Orin we own once that artifact is pinned. Until the soak exists, the site can say Full Model is coming. A named certified model waits on the hash. Fallback-only dollars are allowed later if we want a first charge before the AGX is green; that charge is not a soak.

## Site copy

Allowed:

- "Full Model. Request the whole model. We pick the cheapest route that can run it."
- "Certified on our iron when we have it. A public model if we don't."
- "Your Model if you already have the weights."

Current scope: fallback stays named as fallback. A named certified model waits on the hash. OpenRouter / Groq / OpenAI stay backends, not "our cluster." Cluster or sizing UI waits until the AGX is stable. Your Model and Full Model stay two products.

## Name we did not pick

Catalog, loaded-model lease, try-a-model, model router, inference API. Fine internally. Not the homepage noun.
