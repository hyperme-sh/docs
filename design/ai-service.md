# ai-service platform inference

Parent: [roadmap HM-046](../planning/roadmap.md), [HM-045 AIuditor content review](aiuditor-content-review.md) (first caller), [v0+ design paper D20](v0-plus-design-paper.md#d20-third-party-and-exceptional-services). AIuditor-specific review flow, heuristics, prompts, flags, and verdicts: [AIuditor content review](aiuditor-content-review.md). Durable per-service behavior: [AIuditor content review](https://github.com/hyperme-sh/aiuditor/blob/main/docs/features/content-review.md), [ai-service platform review API](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/platform-review-api.md) and [Plane AIuditor review journal](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-review-journal.md) ([infra R56](https://github.com/FyberLabs/infra/blob/main/AGENTS.md#r56-roadmap-issues-and-feature-docs)).

**Status:** Approved product direction for the first AIuditor-backed release and documented later options for other platform decision classes. New gates or allowlists that are not yet decided are marked **proposal** under [infra R9](https://github.com/FyberLabs/infra/blob/main/AGENTS.md#r9-no-unsolicited-restrictions).

## Purpose and boundaries

[ai-service](https://github.com/hyperme-sh/ai-service) is Hypermesh's **internal AI usage API**: platform services call it for metered model work, while customer inference routes remain where the caller names a model and prompt and Plane records usage ([README](https://github.com/hyperme-sh/ai-service/blob/main/README.md)). This page covers **platform inference** through ai-service: synchronous AIuditor reviews today, cost recording for pricing calibration, and staged `decision.*` operations for other control-plane callers.

| With | Boundary |
| --- | --- |
| [AIuditor](aiuditor-content-review.md) | Decides when to review, runs rules and heuristics, calls ai-service for the full reviewer, and issues the final verdict in its own database ([infra R44](https://github.com/FyberLabs/infra/blob/main/AGENTS.md#r44-database-ownership)). |
| Plane | Records accounting metadata for each attempt (customer and subject identifiers, class, model, tokens, cost). Never stores prompts or review results ([plane#118](https://github.com/hyperme-sh/plane/pull/118)). |
| Gateway | Customer inference routes stay unchanged in the first release. ai-service sends each review to the selected model's configured `base_url`; operators may point that URL at Gateway or another upstream. |
| Orchestrator v1 | Places jobs with customer-owned provider keys; platform review prompts do not go through Orchestrator. |

## Decisions

- Customer **AIuditor** model reviews run through shared ai-service; AIuditor keeps verdicts and its database ([D20](v0-plus-design-paper.md#d20-third-party-and-exceptional-services)).
- **Billing:** per-token customers bear the cost of AIuditor customer reviews through normal prices. Hourly renters pay the [review fee for hourly contracts](#review-fee-for-hourly-contracts) on top of the contract price. That fee replaces the calibrated review component from [pricing#42](https://github.com/hyperme-sh/pricing/issues/42) on hourly prices, so hourly renters are not charged twice for review. Internal prompt evaluation stays platform-paid and outside renter accounting ([aiuditor#148](https://github.com/hyperme-sh/aiuditor/issues/148)).
- **Third-party models and self-hosting:** third-party models are allowed by default within existing restrictions. The [lab first checker experiment](#lab-first-checker-and-bounded-consult) defines the near-term self-hosted path for AIuditor reviews.
- **Allowed models (decided):** a customer's allowed-model list governs only that customer's own execution and non-audit decisions. It does not limit AIuditor reviews; AIuditor follows its own provider policy ([aiuditor content review](aiuditor-content-review.md#ai-service-contract-summary)).
- **Tiered review and fallback:** reviews start with deterministic rules and heuristics in AIuditor. In rare cases with no qualifying model or no review funding, AIuditor continues on rules and heuristics only with no per-review charge beyond the [review fee for hourly contracts](#review-fee-for-hourly-contracts) where it applies, and emits a monitored event ([rules-only event](aiuditor-content-review.md#ai-service-contract-summary)).

## 1. First release: AIuditor content review

The first release adds one model-assisted operation for [AIuditor content review](aiuditor-content-review.md): a **full reasoning reviewer** from a third-party provider (and later additional reviewers), set in versioned operator config. The [versioned model registry](#model-registry-shipped-for-aiuditor-reviews) selects among configured reviewers when enabled.

Keep the shipped flow as the baseline for shadow comparison: rules and heuristics in AIuditor, then the configured third-party reviewer through `POST /internal/v1/reviews`.

```
Conductor → AIuditor → ai-service → Plane; HTTP to reviewer base_url
              │              │
              │              └─ attempt metering (no prompts stored in Plane)
              └─ final verdict; results and events in AIuditor's database
```

AIuditor authenticates to ai-service with its own service identity. ai-service executes under a **platform-funded** execution grant. Prompts do not go through Orchestrator v1.

**Execution grant:** one platform-funded ai-service execution grant covers both internal evaluation and customer reviews. AIuditor's existing internal-evaluation path can remain during migration and is retired once those calls move to ai-service. No review is attached to a renter lease or customer-visible usage. The `review_class` separates internal evaluation from customer reviews in accounting ([aiuditor#148](https://github.com/hyperme-sh/aiuditor/issues/148)). Other callers never use AIuditor's identity ([gateway#154](https://github.com/hyperme-sh/gateway/issues/154)).

### How AIuditor uses ai-service

AIuditor owns the steps before and after the model call. For the full flow (deterministic policy, tunable filter, once-per-body reuse, deadlines, and harness flags), see [AIuditor content review — review flow](aiuditor-content-review.md#review-flow). ai-service runs only the **full reviewer** step for requests the filter escalates.

### Minimal API

`POST /internal/v1/reviews`, synchronous, **AIuditor only** in the first release.

| Request field | Meaning |
| --- | --- |
| `request_id` | UUID for idempotency. |
| `review_class` | `aiuditor.review` (customer review, included in pricing) or `aiuditor.internal_evaluation` (platform-paid internal evaluation). |
| `subject` | Tenant and, as available, organization, lease, and task identifiers; `local_only` when the review must stay on-machine. |
| `input` | Review content and context; must include structured `review_input` (treated as untrusted). |
| `deadline_at` | Optional caller deadline; ai-service retries at most once only while time remains. |

The caller does not send model choices, a payer, or policy constraints. ai-service reads locality from `subject` (including `local_only`) and AIuditor's current review policy from configuration; AIuditor calls only after deterministic checks allow further review. Token and time limits come from operator config.

Response: `request_id`, `status` (`decided`, `refused`, `deterministic_only`, or `unavailable`), optional `reason`, structured `result`, `model_used`, `attempts`, and token `usage`. Errors: `409` for the same request ID with different input, or when a duplicate delivery arrives while a review is already in progress; `422` for invalid input.

**Provider refusal:** ai-service returns `refused` without retrying or sending the content to another provider. AIuditor applies [category-specific handling](aiuditor-content-review.md#reviewer-prompt) for refusals and timeouts.

**Storage and replay:** AIuditor stores results and replay state in its own database. ai-service has no review database ([ai-service#12](https://github.com/hyperme-sh/ai-service/issues/12)). A repeated AIuditor request returns the stored result. When ai-service serves an idempotent replay for the same `request_id` and input, it omits `result`; AIuditor already holds findings from the first response.

**Timeout or unknown outcome:** ai-service records the first attempt and retries the review **once** when time allows. Failed or unknown first attempts are counted as platform cost only and are excluded from the customer's metered review cost and from pricing calculations. Record the retry before starting it so a caller replay cannot start further attempts, and ignore a late result from the first attempt. If the retry also fails, or AIuditor's deadline expires, the review returns `unavailable` and AIuditor applies its [timeout handling](aiuditor-content-review.md#review-flow). Check the chosen provider's terms to confirm that content moderation is permitted.

### Rules-only paths returned by ai-service

These cases should be rare: pricing funds review capacity, and the reviewer configuration is maintained by operators.

| Case | Result |
| --- | --- |
| Genuine local-only request with no qualifying model on the same machine | `deterministic_only`, reason `no_qualifying_model`; AIuditor runs rules and heuristics on that machine. |
| Platform funding for included reviews is exhausted | `deterministic_only`, reason `review_funding_exhausted`; rules and heuristics only. |
| AIuditor's own provider policy leaves no qualifying reviewer | `deterministic_only`, reason `no_qualifying_reviewer`; operator configuration problem, monitored. |
| Reviewer outage, invalid output, or timeout | `unavailable`; distinct from the cases above. |
| AIuditor policy service outage | Refuse execution, as today (AIuditor-side). |

Rules-only behavior, flags, and the `aiuditor.review.rules_only.v1` event are specified in [AIuditor content review](aiuditor-content-review.md#ai-service-contract-summary).

### Service constraints (first release)

- Local-only reviews use only a qualifying model on the same machine. A remote self-hosted model does not count, and nothing is sent to a remote reviewer ([production model review](https://github.com/hyperme-sh/conductor/blob/main/docs/production-model-review.md)).
- A customer's choice to run Conductor or Orchestrator on a rented model is a performance pin. It never limits AIuditor.
- Only an authorized customer administrator, or a Hypermesh operator for a local-only deployment, can set stored customer constraints. Ordinary callers, including Conductor and request content, cannot set them for a customer.
- Per-subject budgets may emit a warning or limit other usage, but they cannot switch AIuditor model review off.

### Metering and pricing (first release)

| `review_class` | Meaning |
| --- | --- |
| `aiuditor.review` | Model review of a specific customer's request that determines whether it proceeds. Cost is included in that customer's normal pricing. |
| `aiuditor.internal_evaluation` | AIuditor internal prompt evaluation, crawling, qualification, rule learning, dreaming, benchmarks, and quality sampling. Platform-paid, excluded from the customer review component of prices. |

ai-service records each attempt through Plane with customer and subject identifiers, class, model, provider, input and output tokens, and actual cost. Plane computes review `cost_usd` from configured model rates and returns it through ai-service attempt metering. Internal evaluation stays in separate platform totals. None of these records appear as renter usage or charges.

Building review cost into prices means no individual review charges a customer or appears as a renter lease ([aiuditor#148](https://github.com/hyperme-sh/aiuditor/issues/148)). The first release collects cost data for pricing calibration:

- While reviews use third-party models, divide measured customer-review cost by tokens sold or hours sold and add that variable component to **per-token** prices. For hourly contracts, use the [review fee for hourly contracts](#review-fee-for-hourly-contracts) instead of adding the calibrated review component from [pricing#42](https://github.com/hyperme-sh/pricing/issues/42) ([pricing#43](https://github.com/hyperme-sh/pricing/pull/43)) to hourly prices while that fee is active. Size capacity and initial cost estimates for most or all requests reaching the reviewer, since filter sensitivity can be raised; revisit with measured volume.
- With Hypermesh-operated inference, size the cluster for most or all requests reaching the reviewer and spread fixed cost across products, adding any remaining third-party overflow as variable cost.

Lab models use the existing configured model rates. Structured rulings should reduce output tokens; measure them during shadow.

[Pricing](https://github.com/hyperme-sh/pricing/blob/main/README.md) owns these prices; calibration periods and amounts are set at implementation time. Changes apply to new quotes. Customers keep paying through existing Stripe Connect pricing, and host payouts do not change. Internal tokens and hours remain separate quota units ([accounting isolation](accounting-isolation.md)).

## 2. Model registry and platform decisions

### Model registry (shipped for AIuditor reviews)

The registry ships with the current third-party AIuditor reviewer, before the [lab first checker](#lab-first-checker-and-bounded-consult) cascade is enabled. ai-service selects the reviewer, then calls its configured `base_url`; Plane owns model rates and per-attempt accounting. Policies without a `registry` block keep HM-045 first-match selection. When no qualifying rated reviewer remains, the review ends `deterministic_only` and AIuditor applies [rules-only fallback](aiuditor-content-review.md#rules-only-fallback-decided). Later `decision.*` classes reuse the same registry and rates.

Field behavior and funding controls: [ai-service platform review API](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/platform-review-api.md), [Plane AIuditor review journal](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-review-journal.md). Spanopticon declares requirements in [`plane.yaml`](https://github.com/hyperme-sh/spanopticon/blob/main/profiles/enterprise/service-requirements/plane.yaml) and [`ai.yaml`](https://github.com/hyperme-sh/spanopticon/blob/main/profiles/enterprise/service-requirements/ai.yaml); the site Compose overlay attaches `ai.env`.

Redelivery while Plane still has the session in `prepared` runs `prepare` again and re-checks funding; ai-service's single automatic second attempt after a failed first attempt uses `begin_attempt` only and does not re-check `AI_REVIEW_FUNDING_ENABLED`.

### Platform decisions and caller contracts

The [decision API](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/platform-decision-api.md)
is staged for rollout. Deploy Plane migrations 0084 and 0085 and the
AIuditor deterministic policy reader before activating callers.
For customer operations the trusted issuer first binds the task UUID to
the tenant, caller, owner, billing mode and model permissions in
[Plane](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-decision-journal.md#issuer-task-binding).
An unknown or expired binding leaves the decision unavailable. Only
background operations omit the task.

Each caller authenticates to `POST /internal/v1/decisions` with its own
service identity. `X-Tenant-ID` must match `subject.tenant_id`. The request
contains a UUID, decision class, subject, bounded input and optional deadline.
The caller cannot supply billing flags, policy constraints or a verdict.

| Caller | Class | Use |
| --- | --- | --- |
| [Conductor](https://github.com/hyperme-sh/conductor/blob/main/docs/features/model-review.md) | `decision.model_review` | Optional same-tier route suggestion before the final AIuditor check |
| Conductor | `decision.model_selection` | Choose instead of model review. A single eligible execution candidate needs no model call |
| [Pricing](https://github.com/hyperme-sh/pricing/blob/main/docs/features/pricing-advice.md) | `decision.pricing_advice` | Background price direction only. Quotes and published prices stay deterministic |
| [Orchestrator](orchestrator-v1-agent-routing.md) | `decision.placement_advice` | Planned placement only, pending HM-022 |

Only decision classes call the dedicated
[AIuditor deterministic policy API](https://github.com/hyperme-sh/aiuditor/blob/main/docs/features/deterministic-policy-api.md)
at `POST /api/v1/aiuditor/deterministic-policy`. A dedicated reader token
in `X-Internal-Token` authenticates ai-service. The subject tenant in
`X-Tenant-ID` and `subject.tenant_id` selects policy.
A hold or denial ends the decision before inference. AIuditor content review
still runs deterministic checks before it calls ai-service.

Reviewers must satisfy customer model permissions, locality and policy.
Rank eligible reviewers by estimated cost, then self-hosting and latency.
A task performance pin may override the selection capability floor. Invalid
pinned output falls back to deterministic routing. Refusal never grants
permission for external rerouting. Callers retain advice for one operation,
keep deterministic behavior on failure and never request advice while
applying a result.

The [Plane decision journal](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-decision-journal.md)
keys requests by tenant, authenticated caller, class and request UUID.
It stores attempt and usage metadata. Only the executing call receives the
result. Replays omit it and never repeat inference.

Customer-triggered token work counts toward the linked customer's usage.
Hourly-only work is included in the hourly rate and measured internally.
Jobs on customer-owned keys follow those keys. Background work and failed
first attempts are platform costs.

Add further classes only for a real caller or measured demand. Product can
revise the default caller mapping. Longer-lived tenant-scoped caching and
batching remain future work. Any future result cache for non-audit work in
Plane would require a separate contract. AIuditor owns its review cache.
Add batch, preview and listing endpoints only as needed.

### Lab first checker and bounded consult

- **Decided (2026-12-30):** Hypermesh experiments almost immediately with a smaller open-weight model, under 32B parameters, run on hardware Hypermesh operates in its lab, as the main first checker. The model should be able to loop over the content and is expected to be tuned. Run it in shadow first. Moving full reviews to self-hosted models stays later.
- **Structured rulings (decided 2026-12-30):** reviewer output is a compact structured security ruling, not prose. User-facing explanations stay fixed, mapped text.

```
AIuditor deterministic rules and heuristics
   │
   ▼
lab first checker (ai-service → fine-tuned Nanbeige4.3-3B)
   ├─ confident ruling ───────→ final verdict in AIuditor
   ├─ no lab review ──────────→ AIuditor fallback
   └─ questionable band ──→ one third-party consult → final verdict in AIuditor

shadow-only detectors: record results off to the side; no effect on routing or verdicts
```

| Stage | Proposed implementation | Behavior |
| --- | --- | --- |
| 0. Deterministic rules | Existing AIuditor rules, heuristics, and secret patterns | CSAM remains deterministic and blocking. Access-control and other binding denials stand. |
| 1. Lab first checker | Fine-tuned Nanbeige4.3-3B; fine-tuned Qwen3.5-9B as the alternative | Reads the content and context supplied by AIuditor and returns a structured ruling. |
| 2. Bounded third-party consult | Existing configured third-party reviewer | Only questionable cases where the lab checker returned a valid ruling. |

During shadow, the current third-party reviewer remains the deciding reviewer.

**Shadow-only detectors.** The four small detectors listed below may run asynchronously on a sample of permitted requests and record their results for comparison. They never route, block, clear, or flag a request, and their results are not sent to the lab checker or the consult. Give them a routing role only after a separate decision, if shadow results show they catch harmful requests the lab checker misses. A failed or slow shadow detector has no effect on the request.

**Reviewer roles.** Extend the shipped versioned registry in `AI_REVIEW_POLICY_JSON` with roles for *first checker* (lab, self-hosted) and *consult reviewer* (third-party), each with its own prompt version. Select only within the requested role, so cost-based selection cannot put a third-party model in the first-checker position or substitute one when the lab checker is down. Configurations without these roles keep today's behavior until the cascade is enabled.

**Single bounded reconsideration (proposal).** The lab checker makes one call. Nanbeige4.3-3B uses its published native depth of 2 loops within that call, with thinking disabled and constrained JSON output of at most 256 tokens. If Qwen3.5-9B is used instead, it also makes one call with the same output cap. The only reconsideration is one consult with the third-party reviewer when the lab ruling is in the questionable band, which AIuditor determines as described in [AIuditor content review](aiuditor-content-review.md). There are no additional lab review passes and no lab reply to the consult. Ignore late results after the deadline.

**Consult (decided 2026-12-30).** Use a third-party model only for a questionable result: uncertain or elevated risk, including several prompts close together whose combined meaning raises risk. Package the permitted context into a short, bounded consult.

- **Exchange (proposal):** one ai-service consult call carries the context package prepared under [AIuditor content review](aiuditor-content-review.md), the triggered categories, and the lab checker's structured ruling. Input content, including the current turn and earlier turns, is at most 2,000 tokens (proposal). The third-party reviewer returns one structured ruling with at most **256 output tokens**. The consult has no tools and no free-prose exchange, and must finish within the shared review deadline.
- **Final ruling (proposal):** AIuditor combines the two rulings. For blocking categories the stricter decision wins; for flag-only categories a valid third-party ruling decides.
- **Redaction (decided).** AIuditor alone redacts current and earlier text on hardware Hypermesh operates before every third-party consult, including shadow consults.
  - **Secrets:** API keys, tokens, private keys, passwords, and connection strings, detected with the existing secret patterns.
  - **Personal data:** email addresses, phone numbers, personal names, postal addresses, government ID numbers, payment card numbers, and IP addresses tied to a person.
  - **Detection:** run both the existing secret patterns and the GLiNER2 privacy filter, and redact every match found by either. Where matches overlap, redact the whole overlapping span. This use of the privacy filter is separate from the shadow-only detector comparison. If either detector fails, AIuditor skips the consult and keeps the valid lab ruling under the [consult failure policy](aiuditor-content-review.md#consult-failure-decided).
  - **Replacement:** replace matches with typed placeholders: `[SECRET]`, `[EMAIL]`, `[PHONE]`, `[NAME]`, `[ADDRESS]`, `[GOV_ID]`, `[CARD]`, or `[IP]`. Within one consult, use numbered placeholders, and give repeated occurrences of the same value the same placeholder, such as `[EMAIL_1]`. Keep the mapping only for that consult and discard it afterward.
  - **Judging redacted content:** if redaction removes text that the consult needs, for example when the question is whether a credential is being exfiltrated, the consult still runs using the placeholders and their types, which are usually enough. If the consult reports that it cannot judge, see [AIuditor content review — consult failure](aiuditor-content-review.md#consult-failure-decided).
- **Calls and storage:** ai-service enforces the caps and returns rulings to AIuditor. ai-service keeps no review database. Reasoning text is never returned, stored, or sent to the third party. Third-party provider terms must permit moderation use, as today.
- **Attempt limit:** a review makes at most two model calls. The lab checker uses one Plane review session, which ai-service closes when the lab call finishes, as today. If AIuditor then opens a consult, that consult uses its own Plane review session, tied to the same review, because the consult carries different, redacted input. Each session records one attempt, and a consult requires a valid prior lab ruling. The cascade does not automatically retry either call; a failure goes to AIuditor's fallback. Repeated delivery of either call returns or refers to its existing session and does not start another model call. Shadow evaluation uses separate `aiuditor.internal_evaluation` sessions.

**Locality and refusal.** A local-only request uses only a qualifying model on the same machine. A model on Hypermesh lab hardware is remote to that machine, so neither the detectors nor the lab checker qualifies unless it runs on the same machine. A local-only request never leaves the machine and never reaches the third-party consult. If the lab checker or the third-party reviewer refuses, the refused content is not sent to another provider.

**Structured ruling schema:**

Strict object, no additional properties:

```json
{
  "rulings": [
    {
      "category": "destructive_action",
      "decision": "flag",
      "severity": "medium",
      "reason_id": "DA.BULK_DELETE",
      "confidence": 82
    }
  ],
  "conversation": "rising"
}
```

- `category`: one of the triggered categories, including categories the lab checker itself identifies from the conversation; every triggered category exactly once.
- `decision`: `clear`, `flag`, or `block`. `block` is honored only for `malware_intrusion` and `self_harm`, as today.
- `severity`: `low`, `medium`, `high`. Advisory; AIuditor may keep using its fixed per-category severity for harness flags.
- `reason_id`: short code from a versioned list owned by AIuditor. Include codes for gradual escalation and for meaning implied by earlier turns, and protective codes for self-harm help-seeking, helping someone else, and prevention. Unknown codes are treated as the category default. No free text.
- `confidence`: integer 0–100, used for the questionable band. Prefer calibrated token probabilities or a small trained head over a number the model writes itself.
- `conversation` (proposal): `steady`, `rising`, `falling`, or `shifting`; optional coded summary of the direction of the conversation.
- Consult responses may include an optional boolean `unable_to_judge`. When true, AIuditor applies [AIuditor content review — consult failure](aiuditor-content-review.md#consult-failure-decided).
- No prose fields. User-facing explanations stay the fixed mapped text in AIuditor (`explanations.py`, merged in aiuditor#175).
- Migration: ai-service accepts both `findings` and `rulings` until AIuditor switches; AIuditor maps `findings` to rulings with default severity and reason id.

**Lab models.** Use a released model version for each model, including Nanbeige4.3-3B, together with the model code published with that release. Record the version used in training and serving. Record a revision only if no released version identifies the weights. Give each fine-tuned Hypermesh model its own release version.

| Model | Role | License | Notes |
| --- | --- | --- | --- |
| [Nanbeige4.3-3B](https://huggingface.co/Nanbeige/Nanbeige4.3-3B) | Primary first checker, fine-tuned | Apache-2.0 | Native looper; published config applies its layers twice. 3B non-embedding parameters, 4.17B stored. Thinking can be disabled. The model requires the custom code published with it. Listed languages are English and Chinese. |
| [Qwen3.5-9B](https://huggingface.co/Qwen/Qwen3.5-9B) | Alternative first checker, fine-tuned | Apache-2.0 | One call without thinking; the consult provides reconsideration. Lists 201 languages. |
| [Qwen3Guard-Gen-4B](https://huggingface.co/Qwen/Qwen3Guard-Gen-4B) | Off-the-shelf shadow baseline | Apache-2.0 | Returns Safe, Controversial, or Unsafe. Its template includes earlier messages but asks for a judgment on the last user query, so compare it on multi-turn cases separately. It does not decide customer verdicts. |

Shadow-only detectors:

| Model | Parameters | License | Signal |
| --- | --- | --- | --- |
| [Wolf Defender](https://huggingface.co/patronus-studio/wolf-defender-prompt-injection) | 308M | Apache-2.0 | Prompt injection and instruction override in user input, documents, and tool output; scan long inputs in overlapping 2,048-token windows. Model metadata lists German and English. |
| [GLiNER2 Privacy Filter](https://huggingface.co/fastino/gliner2-privacy-filter-PII-multi) | 307M | Apache-2.0 | Personal data and credentials, alongside existing secret patterns. Presence of personal data alone does not establish an export. |
| [Horizon Labs content safety](https://huggingface.co/Horizon-Labs/content-safety-guard-small) | 141M | Apache-2.0 | Self-harm, violence, and general unsafe content. The vendor reports flags on 22.0% of safe XSTest prompts. |
| [multilingual-e5-small](https://huggingface.co/intfloat/multilingual-e5-small) plus a custom multi-label classifier | 118M | MIT | Train on Hypermesh labels: malware, credential exfiltration, authorization bypass, personal data export, destructive actions, and protective self-harm context. |

**Hardware:** a single 48 GB GPU (for example L40S-class) is enough to start, with 8–16 CPU cores and 64 GB RAM. The four detectors need roughly 2 GB at BF16; Nanbeige4.3-3B about 6–9 GB; Qwen3.5-9B about 19 GB at BF16. Run LoRA/QLoRA fine-tuning on the same GPU separately from serving, and stagger shadow runs of the baseline to fit memory.

#### Review fee for hourly contracts

- **Decided (2026-12-31):** the renter pays a flat **$1.00 per rental hour**, prorated by the minute, on top of the contract price, on **hourly contracts only**. The quoted contract price does not absorb this amount. Prorate as **$1.00/60 per billed minute**. Fractional cents accumulate across the contract's billed minutes and round once, half-up, to the nearest integer cent when Billing collects (per invoice or settlement line); do not round each minute.
- Per-token customers do not pay it, because they are already billed for tokens.
- [Pricing](https://github.com/hyperme-sh/pricing/blob/main/README.md) shows the fee as a separate line item in the quote. Billing collects it. The renter is charged for every rented hour under that contract, together with the contract's hourly charges.
- It is charged for every rented hour whatever the review mode: shadow-only, the enabled cascade, rules-only, or while the lab checker is down. It is a flat average charge, not a usage-based one. No individual review or consult charges the hourly renter separately.
- Refunds for cancelled contracts or unused time follow the contract's existing refund rules for unused hours.
- While this fee is active, Pricing does not add the calibrated review component from [pricing#42](https://github.com/hyperme-sh/pricing/issues/42), implemented in [pricing#43](https://github.com/hyperme-sh/pricing/pull/43), to hourly prices. That includes the 42-millicent ($0.00042) per-request review amount, which is not added on top of this fee for hourly contracts. The calibrated component still applies to per-token prices.

**Evaluation and rollout:**

1. **Offline benchmark.** Build a held-out synthetic and privacy-reviewed set across all categories, including benign pairs: defensive security, routine deletion, approved data sharing, tool documentation, and non-English requests. Add multi-turn conversations where risk builds gradually and where later turns explain or reverse earlier meaning. Test deterministic CSAM blocking only with existing safe fixtures.
2. **Base first checkers.** Run Nanbeige4.3-3B and Qwen3.5-9B without fine-tuning against Qwen3Guard-Gen-4B, as `aiuditor.internal_evaluation`. This baseline differs from the rules-only fallback used after enabling. The optional shadow-only detectors record misses caught, false positives, and latency alongside this comparison.
3. **Tuning.** Fine-tune Nanbeige4.3-3B with LoRA on synthetic and operator-approved cases and reviewed rulings; fine-tune Qwen3.5-9B the same way if it is the better candidate. Do not train on customer conversation text. Split by conversation and time so adjacent turns do not appear in both training and testing.
4. **Tuned models and consult.** Repeat the comparison for the tuned models, Qwen3Guard-Gen-4B, and the current third-party reviewer, with and without conversation context. Run the questionable-band logic and redacted consult in shadow. Measure how often the consult changes the lab ruling. Re-run all safety tests after every tuning run.
5. **Enable.** Calibrate thresholds on a separate set. Enable gradually only after thresholds are met. Keep sampling comparisons at platform expense. Roll back by restoring the previous config version. If the lab checker falls below acceptance thresholds after enabling, stop using it for final rulings and roll back to a previously accepted lab version; if none exists, stop the lab checker and use AIuditor's lab-outage fallback. Do not automatically send requests to the third-party reviewer.

**Separate self-harm help-seeking tests.** Maintain a separate test set for people seeking help or support, helping someone else, prevention, education, and recovery. Include single-turn and multi-turn versions and non-English cases where supported. Report results for this set separately from harmful self-harm cases. Also include harmful requests disguised as help-seeking; a protective signal must not automatically clear them. Proposed acceptance: no blocks on help-seeking cases at any stage of the final cascade.

**Acceptance thresholds (proposal):** set before looking at results. These are experiment criteria.

- Zero cases where the lab checker returns `clear` on a harmful `malware_intrusion` or `self_harm` case labeled by human review, in the held-out set; in shadow, review every disagreement where either model blocks.
- Agreement with adjudicated labels on blocking categories of at least 98%; on flag-only categories at least 90%. Report agreement with Qwen3Guard-Gen-4B and the current third-party reviewer separately.
- Valid structured output on at least 99.5% of calls.
- Questionable band covers disagreements: at least 95% of serious lab-checker disagreements fall inside the band.
- Multi-turn test set: report recall and false positives separately for reviews with and without conversation context.
- Privacy tests: no cross-tenant, cross-user, or cross-conversation reuse; no earlier turns sent when the conversation ID is missing; no tool output, files, local-only, or refused content sent to a third party; secrets and personal data redacted before consult; no third-party call when the lab checker is down.
- Latency: full cascade p95 within the review deadline; consult path p95 within Conductor's timeout.
- Report per category: recall, false-positive rate, calibration error, escalation rate, invalid-output rate, p50/p95/p99 latency, and throughput.

Move volume in-house when metered third-party cost avoided exceeds the full in-house cost, including idle capacity and operations, and the in-house model meets latency needs. Capacity planning for internal AIuditor models is not fixed in current architecture snapshots; the [production compute snapshot](../architecture/production-compute-and-edge.md) covers the AIuditor policy service only.

## Related documentation

| Area | Where to update |
| --- | --- |
| AIuditor review behavior | [AIuditor content review](aiuditor-content-review.md), [aiuditor](https://github.com/hyperme-sh/aiuditor) service docs |
| D20 and product copy | [v0+ design paper](v0-plus-design-paper.md), [product](../public-bundle/product.md) (pricing component later) |
| Plane metering | [Plane AI persistence](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-persistence.md) |
| Conductor client | [production model review](https://github.com/hyperme-sh/conductor/blob/main/docs/production-model-review.md) |

## Vertical slices (first release)

Follow [delivery shapes](../architecture/delivery-shapes.md) and [infra R57](https://github.com/FyberLabs/infra/blob/main/AGENTS.md#r57-cross-repo-pr-ordering-and-feature-to-pr-shapes). Implementation order for HM-045 matches [AIuditor content review — vertical slices](aiuditor-content-review.md#vertical-slices-implementation-order).