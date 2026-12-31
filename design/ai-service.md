# ai-service platform inference

Parent: [roadmap HM-046](../planning/roadmap.md), [HM-045 AIuditor content review](aiuditor-content-review.md) (first caller), [v0+ design paper D20](v0-plus-design-paper.md#d20-third-party-and-exceptional-services). AIuditor-specific review flow, heuristics, prompts, flags, and verdicts: [AIuditor content review](aiuditor-content-review.md). Durable per-service behavior: [ai-service platform review API](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/platform-review-api.md) and [Plane AIuditor review journal](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-review-journal.md) ([infra R56](https://github.com/FyberLabs/infra/blob/main/AGENTS.md#r56-roadmap-issues-and-feature-docs)).

**Status:** Approved product direction for the first AIuditor-backed release and documented later options for other platform decision classes. New gates or allowlists that are not yet decided are marked **proposal** under [infra R9](https://github.com/FyberLabs/infra/blob/main/AGENTS.md#r9-no-unsolicited-restrictions).

## Purpose and boundaries

[ai-service](https://github.com/hyperme-sh/ai-service) is Hypermesh's **internal AI usage API**: platform services call it for metered model work, while customer inference routes remain where the caller names a model and prompt and Plane records usage ([README](https://github.com/hyperme-sh/ai-service/blob/main/README.md)). This page covers **platform inference** through ai-service: synchronous AIuditor reviews today, cost recording for pricing calibration, and later `decision.*` operations for other control-plane callers.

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

## 2. Model registry and later platform decisions

### Model registry (shipped for AIuditor reviews)

The registry ships with the current third-party AIuditor reviewer, before [self-hosted reviewers](https://github.com/hyperme-sh/ai-service/issues/20). Selection runs **before any model call**. Field-level behavior lives in [ai-service platform review API](https://github.com/hyperme-sh/ai-service/blob/main/docs/features/platform-review-api.md) and [Plane AIuditor review journal](https://github.com/hyperme-sh/plane/blob/main/docs/features/ai-review-journal.md) (shipped in [plane#239](https://github.com/hyperme-sh/plane/pull/239) at `bc10fa82a2ab4edd62257d993d06ab878d1c5bb7`, [ai-service#29](https://github.com/hyperme-sh/ai-service/pull/29) at `6747995e015e921e5b0073f81059aad032548966`).

**Operator config:** versioned `AI_REVIEW_POLICY_JSON` lists reviewers (`model`, `provider`, `base_url`, moderation and locality flags) and an optional top-level `registry` block with `aiuditor_capability_floor`, per-class `decision_capability_floors` (for later decision classes), and token assumptions used only for ranking. Each reviewer may carry registry metadata (`capabilities`, `self_hosted`, `latency_ms`, optional `data_handling`, listed-only `trust_labels`). Spanopticon wires the settings for Compose and Helm ([spanopticon#372](https://github.com/hyperme-sh/spanopticon/issues/372)): shared `PLANE_AI_TOKEN` on Plane and ai-service, `AI_REVIEW_MODEL_COSTS_JSON` on Plane, and Compose overlays that attach `ai.env`.

**Rates:** Plane alone owns model rates through `AI_REVIEW_MODEL_COSTS_JSON`. ai-service reads them with `POST /api/v1/hypermesh/internal/ai/{tenant}/model-rates`; reviewer entries do not embed prices. Operators declare a rate for every configured model id or a `default`. Plane returns `503` with explicit errors when a rate is missing or configuration is invalid, and never invents a fallback rate. `begin_attempt` may include the selected `model` so Plane verifies that rate before the upstream call.

**Selection:** Policies **without** a `registry` block keep the HM-045 first-release behavior: the first eligible reviewer in configuration order. With `registry`, ai-service filters on moderation permission, `subject.local_only`, capability floors, and data-handling constraints; drops models Plane cannot rate; prefers qualifying **self-hosted** models; ranks the rest by estimated attempt cost (a positive `complete_flat_usd` replaces the token-based estimate); breaks ties toward self-hosted, then lower `latency_ms`. When every qualifying candidate is unrated or none qualify, the review finishes `deterministic_only` and AIuditor applies [rules-only fallback](aiuditor-content-review.md#rules-only-fallback-decided) without calling a model.

**Funding:** Customer review funding is gated by `funding.enabled` in `AI_REVIEW_POLICY_JSON` and by Plane `AI_REVIEW_FUNDING_ENABLED`. When funding is disabled, ai-service completes a rules-only session without requiring rates. Retries re-check Plane's funding gate. Optional trust labels in the registry remain an unadopted **proposal** (R9).

### Later: `decision.*` platform classes

Add the following classes only when there is a real caller or measured volume. The neutral class mapping is a default that product can override. They reuse the same registry and Plane rates; `decision_capability_floors` apply when those classes ship.

| Purpose | Later class | Caller |
| --- | --- | --- |
| Conductor model review | `decision.model_review` | Conductor. Optional suggestion that cannot change the policy tier; AIuditor's final check remains. |
| Pricing | `decision.pricing_advice` | [Pricing](https://github.com/hyperme-sh/pricing) |
| Model selection | `decision.model_selection` | Conductor |
| Placement | `decision.placement_advice` | Orchestrator under HM-022 ([design](orchestrator-v1-agent-routing.md)); Orchestrator does not call pricing or model-selection classes. |
- **Policy and constraints:** ai-service reads AIuditor's current deterministic verdict for every decision class; callers do not supply it. Every candidate and fallback must satisfy that verdict, locality, and the class's constraints. An external reroute after a model refusal still needs explicit permission. A performance pin may put a non-audit class below its floor; if that model returns invalid output, use deterministic rules. AIuditor ignores performance pins and customer allowed-model lists.
- **Billing for decision classes (proposal):** charge token-billed customers as customer token usage only for decisions caused by their own tasks. For hourly-only customers, include such decisions in the hourly rate and meter their cost internally, as with AIuditor. Calls that a customer did not initiate, such as platform scheduling, background pricing analysis, crawling, or internal experiments, are paid by the platform. ai-service derives this from the authenticated caller and the linked customer task.
- **Efficiency:** longer-lived caching in Plane for non-audit results and in AIuditor's database for review results, beyond the first release's short reuse across repeated reviews of one body, always scoped per tenant; and batching. Extend the synchronous API and add batch, preview, and listing endpoints only as needed.
- **Loops:** executions never trigger another decision call. Add per-request loop-control fields only if callers create nested decisions.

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