# Voice and audience

Date: 2026-08-23
Updated: 2026-09-21
Author: Fyber Labs

**The audience is the customer. Every page is edited by a person before it ships. Internal tooling does not appear in the product.**

We are shipping public sites and an MVP people will pay for. Internal notes that only their author can parse are a defect. Docs may be terse. They must still be readable by a person who will implement or buy.

The customer-audience test is not hyperme.sh-only. Every public Fyber surface uses it. Surfaces, what stays off the page, and who reviews: [public-sites.md](public-sites.md).

## Three audiences

Internal tooling is never an audience.

**Customers.** Human renters, human hosts, and **external agents** (their tools or API clients using Your Model or Full Model). Same public nouns. Errors, receipts, OpenAPI descriptions: what they can buy, cost, certified vs not. An outside agent is a customer. Write for them. Internal tooling names, Path A / Path B, soak, Panopticon, agent ids, SKU hashes, "we decided," and an automation-team company page stay off the site and off product nouns. "Copy stays honest" and "honest claims/copy" stay off the page too: author instructions, not customer sentences. Say the product state. [vocabulary.md](vocabulary.md).

**Investors.** Investor briefings are private and are not published in this
repository. Not an offering. First-party numbers only. Still no fake stats, no
automation-team claims, no Thor public SKU.

**Internal readers.** Maintainers, contractors and future hires shipping the MVP. This repo and code comments that ship. Path A / Path B are retired as standing docs/ops nouns — say hardware intake, host certification, lab soak / AGX bench runs, lease, catalog, host enroll, test Stripe smoke. Code identifiers `path_a*` and `path_b*` keep their names until the rename lands ([vocabulary.md](vocabulary.md)). Write as instructions to a person. Skip numbered decision dumps and repeated recaps of every rule.

## Words

Public nouns: Hypermesh / Hyperme.sh, Your Model, Full Model, certified, receipt, host, renter. AIuditor is a branded product and may be named publicly (2026-10-10); say only what is built ([aiuditor-roadmap-2026-10-10.md](aiuditor-roadmap-2026-10-10.md)).

Public design/review state names live in [design-review-states.md](design-review-states.md). Main pair: design approval, then final approval. Not site copy.

Private nouns: soak, scorecard, control plane, purchase/identity cert. Fine in docs. Not on the site. Path A / Path B are also retired as standing docs/ops nouns — name the concrete cut. [vocabulary.md](vocabulary.md).

Customer-facing copy stays off: bare Hyperme, TOPS as speed, fake stats, personal names not in the company, Thor as a public SKU, "copy stays honest," "honest claims/copy." Same list on investor-facing company copy. "Copy stays honest" is an author instruction: keep the claims true; do not narrate honesty on the page. Docs name the company, Fyber Labs, rather than individuals. People outside the company and internal tool names stay off company and customer copy.

Look, color, and type live in [brand.md](brand.md). Hard constraints (not / paused / block / stop) live in architecture and roadmaps, once, with a reason: [vocabulary.md](vocabulary.md).

## Test

Before you publish a sentence, ask: would a renter, a host, or an outside agent calling the API understand why this is here? If the only reader who gets it is one of our agents, rewrite or keep it off the site. Same test on every public surface in [public-sites.md](public-sites.md).
