# Managed-machine telemetry and intake privacy

Design for [#523](https://github.com/hyperme-sh/hypermesh-docs/issues/523), supporting
[fleet health #522](https://github.com/hyperme-sh/hypermesh-docs/issues/522).
Operator: **Fyber Labs TN LLC**. This is an implementation contract, not a claim
that collection, consent controls or request handling are deployed. It grants no
collection permission. Website policy delivery remains in
[hypermesh #77](https://github.com/hyperme-sh/hypermesh/issues/77).

For Visor crashes only, the [v0 crash amendment](visor-crash-consent.md) permits
private local dumps, requires approval of each exact sanitized event and uses
device-local consent. It supersedes the crash-specific persistence, synchronization
and retention rules below; raw dumps never upload. Other categories and clients
retain this baseline.

## Host analytics amendment

The November 17, 2026 [Host reporting decision](host-crash-reporting.md)
supersedes the Host-specific optional-consent requirements below: Host analytics
uses accepted Terms of Service, without another category or per-report prompt.
Raw dumps stay local, cleanup remains required before raw capture, and collection
configuration and digest activation remain disabled. Other clients retain the
consent requirements below.

## Consent and boundaries

Hosts, Visor, web, desktop and phone clients start with five independent choices
off: OS health, sensors, service health, crashes and human reports. Enrollment,
login, an upgrade, accepting general terms and an administrator's fleet setting
do not grant an individual's optional consent. Organization policy can prohibit
collection; it cannot override an individual's refusal. Shared machines require
a declared device administrator and the affected user's choice before collecting
user-associated observations. Without that distinction, collection stays off.

Show each category's purpose, allowed fields, destination, retention and current
choice before enabling it. No preselected boxes or bundled acceptance. Record a
versioned consent decision bound to subject, tenant, device, category, purpose and
notice version. New purposes or expanded fields require a new opt-in. Keep the
minimal decision record separate from telemetry and protect it as personal data.

Withdrawal takes effect locally before the UI reports success: stop sampling,
stop uploads and discard queued records for that category. The ingestion service
checks the current consent revision too, rejecting stale uploads and retries.
An offline client cannot upload until consent is synchronized. Restart, logout,
tenant switch and replay cannot restore revoked consent. Existing stored data
expires under retention unless deletion is requested; explain this distinction.
Essential transaction/security records are separate, documented processing, not
an exception that silently enables these optional categories. Refusal must not
change pricing or deny unrelated service.

## Allowed data and two-stage minimization

| Category | Allowed observations | Excluded by default |
|---|---|---|
| OS health | Coarse OS/version family, uptime bucket, CPU/memory/disk utilization | Usernames, hostname, process command lines, file paths |
| Sensors | Temperature, utilization, power and bounded disk-health counters | SMART serial numbers, MAC addresses, precise location, raw device inventories |
| Service health | Service/version, duration bucket, result class and bounded counters | Request/response bodies, query strings, tokens, cookies, user-entered labels |
| Crashes | Error code, sanitized stack symbols and release identifier; Visor uses the narrower [fixed event schema](visor-crash-consent.md) | Memory dumps in uploads, source snippets, environment, prompts, file contents, screenshots; only Visor may persist private local dumps under the amendment |
| Human reports | Explicitly submitted text after preview, category and optional contact route | Automatic attachments, clipboard, filesystem or conversation capture |

Prompt bodies are never part of this telemetry contract. Do not log them by
default or enable prompt logging through a diagnostics toggle. Human reports may
contain personal information: warn before submission, redact known secrets and
prompt/file excerpts, let the sender edit the preview, and restrict support
access. Intentional contact details belong in a separate encrypted intake record,
not metrics labels or log attributes. Do not promise that free-text redaction can
recognize every personal detail.

Use an allowlisted typed schema, bounded strings, numeric ranges and enum labels.
The on-machine collector filters before persistence or transmission. The
OpenTelemetry Collector independently repeats the allowlist and removes unknown
attributes, authorization headers, network addresses, user identifiers and prompt
fields before exporters. Invalid records are dropped without logging their raw
contents. Scrubbing failures stop export. Hashing an identifier does not make it
anonymous: tenant/device pseudonyms remain personal data with restricted access.

Use rotating scoped identifiers, with the subject-to-storage mapping in a separate
access-controlled index for export and deletion. No cross-tenant joins, public
per-device dashboards or high-cardinality user labels. Disable SDK automatic user,
IP, page URL, session replay and exception-body capture. Azure Monitor/Application
Insights canaries in [CLI #21](https://github.com/hyperme-sh/hypermesh-cli/issues/21)
and [website #67](https://github.com/hyperme-sh/hypermesh/issues/67) obey these same
rules before exporter activation; a canary is not exempt from consent.

## Retention contract

These are proposed product maxima, not statutory retention periods. Implement
both TTLs and deletion jobs; measure expiry from collection, never last access.

| Store/data | Maximum retention |
|---|---|
| Local offline telemetry queue | 24 hours; discard immediately on withdrawal |
| Subject/device-linked metrics | 30 days |
| Service/OS logs | 14 days |
| Sanitized crash reports | 30 days |
| Accepted human reports/contact details | 90 days after closure, 180 days total |
| Rejected or spam submissions | 7 days; no raw payload in abuse logs |
| Temporary exports | 7 days; authenticated download links expire within 24 hours |
| Consent and request-resolution audit metadata | 24 months after withdrawal or request closure |
| Backup copies | 30 days; isolated from ordinary reads and expiry enforced |

Do not retain raw telemetry for indefinite aggregates. An aggregate may outlive
these limits only after a documented deidentification assessment and an inability
to single out or relink a person/device; otherwise the original TTL applies.
Legal holds require a specific documented basis, narrow scope, restricted access
and review date. Notify requesters of applicable deletion exceptions; no blanket
"backup" or "security" exemption. On restore, apply deletion tombstones before
reopening reads or exports. Keep tombstones for the remaining backup lifetime,
without retaining the deleted content.

## Tenant and consumer rights

Provide an authenticated privacy-settings path and a public contact path that
does not require account creation. Before launch, publish and verify the actual
Fyber Labs TN LLC privacy contact; no placeholder address or unstaffed form may
appear in the public notice. An administrator can request the organization's
scoped data, not another tenant's data or an individual's private intake. Consumers
can request their own data even after leaving a tenant. Resolve identity with the
minimum necessary verification and support authorized-agent requests where
required; do not demand extra telemetry as identity proof.

Inventory every destination, processor, queue, cache, index and backup class.
Export machine-readable category records, purposes, destinations and consent
history, excluding other people's data and secrets. Correction updates inaccurate
subject information without silently rewriting operational measurements. Deletion
first blocks further matching ingestion, then removes records and derived indexes,
propagates processor requests, revokes exports, and tracks failures until resolved.
Return a scoped completion or an explained partial refusal, never success while a
known destination is outstanding. A subject-specific request is not a tenant-wide
purge. Rate limits must not prevent exercising rights.

Use a 45-day initial response target, with any permitted extension communicated
within that period. Provide Virginia refusal appeals and resolve them within
60 days, including the Attorney General complaint route when denied. Confirm
jurisdiction-specific verification, notices, deadlines and exceptions with counsel;
the implementation must support shorter applicable deadlines rather than assume
45 days covers every request. Track requests separately from optional telemetry.

## Public notice and processor controls

The conspicuous policy link belongs on the first meaningful screen, enrollment,
privacy settings and intake submission. State the effective date and change-notice
method, operator identity, actual categories/purposes, processor recipient classes,
retention, rights/contact methods, appeal process and how browser signals are
handled. Describe only the deployed production business. Keep this proposed
contract private until each corresponding claim is true.

Design commitment: do not sell personal information or share it for cross-context
behavioral advertising. No advertising SDK, secondary model-training use or
unrestricted vendor reuse belongs in these paths. Review analytics/crash processor
terms and destinations; if a proposed path constitutes sale/sharing, keep it off
until the required opt-out, Global Privacy Control handling and notice exist.
GPC must never be treated as consent to diagnostics. Distinguish GPC from legacy
Do Not Track and accurately describe both; do not imply universal DNT support.
Contracts restrict processors to instructed purposes and require deletion,
security and subprocessor controls. Sensitive data and children's data need a
separate reviewed design; optional intake is not permission to collect them.

## Delivery and checks

- Spanopticon #80 owns the scoped consent/request APIs and destination index.
- Visor #171 and Hypermesh #79 own category controls and local collection gates;
  Host and other clients must use the same revision/withdrawal contract.
- Infra owns configured expiry, exporter filtering, private access and restoration
  tombstones. Application owners implement category schemas and ingestion refusal.
- Unit/contract checks cover default-off, independent choices, stale revisions,
  withdrawal during upload, offline restart, tenant switching, hostile attributes,
  secret/prompt/serial-number canaries, retention boundaries and partial deletion.
- Scheduled CI covers the composed consent-to-export/deletion path, processor
  failure recovery and restore filtering using declared fixtures. No manual shared
  validation or collection activation is part of this design PR.

Counsel-required privacy work remains required regardless of present statutory
thresholds. Completing this design does not certify legal compliance or enable
collection; implementation issues track the concrete controls.

## Legal sources checked November 13, 2026

- [California DOJ CCPA overview](https://oag.ca.gov/privacy/ccpa) and
  [CPPA rights FAQ](https://cppa.ca.gov/faq): access, deletion, correction,
  sale/sharing choices and notice obligations.
- [California DOJ on CalOPPA notices](https://oag.ca.gov/privacy/facts/online-privacy/privacy-policy):
  conspicuous privacy-policy publication and truthful disclosures.
- [Virginia §59.1-577](https://law.lis.virginia.gov/vacode/title59.1/chapter53/section59.1-577/):
  consumer requests, response extensions and appeals.
- [Virginia §59.1-578](https://law.lis.virginia.gov/vacode/title59.1/chapter53/section59.1-578/):
  minimization, purpose limitation, sensitive-data consent and meaningful notice.
