# Visual brand

Status: decided. 2026-09-01. Scope/sequence: 2026-09-02.
Agreed: 2026-09-01. Scope: 2026-09-02 (morning ET). Odoo/GitLab: 2026-09-02. s3r.ch this pass: 2026-09-02.
Parent: [voice.md](voice.md), [marketing-site.md](marketing-site.md)
Does not replace: [voice.md](voice.md) (words/audience), [public-sites.md](public-sites.md) (copy gate / review), [marketing-site.md](marketing-site.md) (what the public page may claim)

## Position

We serve AI and the humans who integrate with them. Fashionable cybernetics. Brand for the renter (a person plus their agent), not for our internal bot thread. Internal conversations are not the audience. Same test as [voice.md](voice.md): if only our agents get the vibe, rewrite.

Instrument, not costume. A spec sheet that got a good designer. Not Blade Runner, not Midjourney purple, not a chat-app gradient.

## Color

Purple is what humans think AI looks like. Out.

What an AI would pick is a flight instrument: max contrast, no gradient, one color that means "this is the reading."

| Role | Job | Suggested |
|---|---|---|
| Ground | Warm near-black. Not navy-violet, not pure `#000`. | `#0E0F0C` |
| Ink | Paper, not blue-white. | `#E8E6DC` |
| Signal | Amber. Phosphor, warning lamp, certified. The identity accent. | `#F5C400` |
| Status | Green and red: pass/fail, host certification, lease health. Status only, not the brand color or a green-AI-startup identity. | status only |

Light paper ground is allowed later for print/receipts. Default product UI is the dark instrument.

Those four roles are the design.

No cyan-on-black as the look. No purple/violet gradients. No atmospheric fog.

## Reader

Decided 2026-09-02.

Two orthogonal axes. Not four themes.

Ground: dark / light. Already decided above. Dark is the instrument. Light is the paper receipt.

Reader: human / AI. Same org, same data, same gates. Not a second product. Not a second dashboard.

AI mode is the dense instrument: tables first, hashes and cents visible, stable column names, copy-as-API. What an agent, or a human sitting with one, would pick.

Human mode is the same screen with labels a person can invite members on. Friendlier copy. Raw ids behind a copy control. Host certification shown to renters as certified / not. `path_b_state` may stay on the host table for operators.

| Surface | Reader |
|---|---|
| Portal (Panopticon Hypermesh admin UI, `/dashboard/hypermesh`) | human. That admin is a person. |
| CLI and API | already AI. No HTML mode toggle. |
| hyperme.sh public catalog | human. Renter checkout. |

Agents still do not scrape. AI mode is a presentation for a human sitting with an agent. The machine contract stays REST: portal JWT or API key + paid ticket. `?reader=ai` is presentation, not an agent door. AI-mode HTML is not the agent API.

Scope: public Fyber sites share this brand. Sequence: (1) hyperme.sh is the learning surface (done/learning), (2) fyberlabs.com next, with s3r.ch included in this public-site pass (merged). The Hypermesh portal follows hyperme.sh, not in parallel. Odoo and GitLab stay vendor-released. No custom Fyber skin, fork, or restyle.

CSS: two classes or data attributes (`data-ground=dark|light` and `data-reader=human|ai`). Not four stylesheets. Reuse the palette above.

This file is the reference. Site work lives in cchamilt/hypermesh (hyperme.sh) first. Portal follows hyperme.sh. fyberlabs.com and s3r.ch are this public-site pass. Slice 4 IR door lives in the router-roadmap.

## Type

Inter is the purple of fonts. Out. Orbitron / Audiowide / costume-cyber fonts: out.

- Human UI: a sharp grotesk. Not friendly-round SaaS.
- Facts: tabular mono for hashes, measured numbers, lease ids, catalog ids.
- Family: Recursive (OFL) is the type candidate. One family that flexes UI to data. If Recursive cannot load, pick another OFL grotesk+mono pair with tabular figures.

## Copy in the UI

This is look, not [voice.md](voice.md)'s noun list.

High contrast. Straightforward facts. Lists and tables over paragraphs. Agents should be able to parse the page. Humans who work with them should feel the same seriousness.

Out as house style: decorative unicode, emoji as ornament, em dash as the default clause joiner. Keep it functional. Costume punctuation stays off the brand.

## Surfaces this binds

Public Fyber sites. Sequence: hyperme.sh first (learning surface, done/learning), fyberlabs.com next, s3r.ch in this public-site pass. The Hypermesh portal follows hyperme.sh, not in parallel. Customer receipts/errors that a renter or outside agent sees. Internal ops dashboards may stay denser but should not reintroduce purple/Inter as "our look."

s3r.ch is merged / in this public-site pass. Odoo and GitLab stay vendor-released. Optional later: map ground/ink/signal onto each product's native theme tokens only. No custom CSS skin. No Recursive-forced admin. No Hypermesh portal chrome on those tools. No fork. Same first-party seriousness as [analytics.md](analytics.md). This file is still Hypermesh SoT.
