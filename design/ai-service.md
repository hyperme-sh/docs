# ai-service platform inference

Parent: [roadmap HM-046](../planning/roadmap.md), [HM-045 AIuditor content review](aiuditor-content-review.md) (first caller), [v0+ design paper D20](v0-plus-design-paper.md#d20-third-party-and-exceptional-services). AIuditor-specific review flow, heuristics, prompts, flags, and verdicts: [AIuditor content review](aiuditor-content-review.md). Durable per-service behavior: [ai-service platform review API](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/platform-review-api.md) and [Plane AIuditor review journal](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-review-journal.md) ([infra R56](https://github.com/FyberLabs/infra/blob/main/AGENTS.md#r56-roadmap-issues-and-feature-docs)).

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
- **Billing:** every customer, including hourly-only customers, bears the cost of AIuditor customer reviews through normal prices. Internal prompt evaluation stays platform-paid and outside renter accounting ([aiuditor#148](https://github.com/hyperme-sh/aiuditor/issues/148)).
- **Third-party models and self-hosting:** third-party models are allowed by default within existing restrictions. Hypermesh intends to host AIuditor reviewer models in-house when measured volume justifies the cost.
- **Allowed models (decided):** a customer's allowed-model list governs only that customer's own execution and non-audit decisions. It does not limit AIuditor reviews; AIuditor follows its own provider policy ([aiuditor content review](aiuditor-content-review.md#ai-service-contract-summary)).
- **Tiered review and fallback:** reviews start with deterministic rules and heuristics in AIuditor. In rare cases with no qualifying model or no review funding, AIuditor continues on rules and heuristics only, free of charge, and emits a monitored event ([rules-only event](aiuditor-content-review.md#ai-service-contract-summary)).

## 1. First release: AIuditor content review

The first release adds one model-assisted operation for [AIuditor content review](aiuditor-content-review.md): a **full reasoning reviewer** from a third-party provider (and later additional reviewers), set in versioned operator config. The [versioned model registry](#model-registry-shipped-for-aiuditor-reviews) selects among configured reviewers when enabled.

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

- While reviews use third-party models, divide measured customer-review cost by tokens sold or hours sold and add that variable component to per-token and hourly prices. Size capacity and initial cost estimates for most or all requests reaching the reviewer, since filter sensitivity can be raised; revisit with measured volume.
- With Hypermesh-operated inference, size the cluster for most or all requests reaching the reviewer and spread fixed cost across products, adding any remaining third-party overflow as variable cost.

[Pricing](https://github.com/hyperme-sh/pricing/blob/main/README.md) owns these prices; calibration periods and amounts are set at implementation time. Changes apply to new quotes. Customers keep paying through existing Stripe Connect pricing, and host payouts do not change. Internal tokens and hours remain separate quota units ([accounting isolation](accounting-isolation.md)).

## 2. Model registry and platform decisions

### Model registry (shipped for AIuditor reviews)

The registry ships with the current third-party AIuditor reviewer, before [self-hosted reviewers](https://github.com/hyperme-sh/ai-service/issues/20). ai-service selects the reviewer, then calls its configured `base_url`; Plane owns model rates and per-attempt accounting. Policies without a `registry` block keep HM-045 first-match selection. When no qualifying rated reviewer remains, the review ends `deterministic_only` and AIuditor applies [rules-only fallback](aiuditor-content-review.md#rules-only-fallback-decided). Later `decision.*` classes reuse the same registry and rates.

Field behavior and funding controls: [ai-service platform review API](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/platform-review-api.md), [Plane AIuditor review journal](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-review-journal.md). Spanopticon declares requirements in [`plane.yaml`](https://github.com/hyperme-sh/spanopticon/blob/main/profiles/enterprise/service-requirements/plane.yaml) and [`ai.yaml`](https://github.com/hyperme-sh/spanopticon/blob/main/profiles/enterprise/service-requirements/ai.yaml); the site Compose overlay attaches `ai.env`.

Redelivery while Plane still has the session in `prepared` runs `prepare` again and re-checks funding; ai-service's single automatic second attempt after a failed first attempt uses `begin_attempt` only and does not re-check `AI_REVIEW_FUNDING_ENABLED`.

### Platform decisions and caller contracts

The [decision API](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/platform-decision-api.md)
is staged for rollout. Plane migration 0084 is in main. Class activation
depends on Plane support, the AIuditor reader and deployment of each service.
Customer operations also require an authoritative linked task.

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
at `POST /api/v1/aiuditor/deterministic-policy`. The reader token and
`X-Caller-Tenant-ID` identify ai-service. The subject tenant selects policy.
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

### Self-hosted AIuditor inference

Start with the third-party reviewer. When measured volume justifies it, add a smaller self-hosted first-pass reviewer: after rules, heuristics, and an optional cache, it finishes clear cases and escalates uncertain or high-risk ones to the full reviewer. Before it can finish reviews on its own, validate it against the full reviewer, set acceptance thresholds, and keep sampling comparisons at platform expense. Stop using it if it falls below those thresholds. Later, move full reviews to self-hosted models that meet the AIuditor floor. Self-hosted means hardware Hypermesh operates.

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