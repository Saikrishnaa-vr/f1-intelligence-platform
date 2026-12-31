# Race results domain contract

**Status: draft proposal; not approved or implemented as written.** This
source-neutral contract is intended for review before a race-results read
model is finalized. It addresses the [race explorer question](../roadmap.md):
what were the classified results for a selected race? It does not define HTTP,
database, telemetry, prediction or dashboard contracts.

Source-specific mapping, observed limitations and evidence are in the
[Jolpica assessment](./jolpica-source-assessment.md). Where that assessment
describes provider behavior, it is evidence about that provider, not a
universal Formula 1 rule.

## User-selected M1-01 rules

For the local normalizer story, the user selected these rules on 2026-12-31:

- Keep classification `unknown` unless a separately reviewed reliable mapping
  exists; do not infer it from status, position or points.
- Reject the response explicitly if the source driver ID is missing or null;
  do not generate an ID from a name or row position.
- Allow input without caller request context, but always label coverage
  `unverified`; a matching caller assertion is not source-completeness proof.
- Preserve finite signed decimal points and exponent forms under the current
  source-adapter grammar, retaining the reported text. Acceptance of a value
  is not a claim that a negative award is valid under sporting rules.
- Preserve omitted, explicitly null and reported values as distinct
  observations; do not infer why a value is unavailable.

For this bounded normalizer, use these additional conservative decisions:

- Preserve the source order and every row of an accepted response; do not
  invent a result-entry ID or deduplicate by driver or row index. Reject the
  whole response, with an error, rather than silently dropping an invalid or
  unidentified row. Durable entry identity remains a later integration gate.
- Retain the represented source values/text and provenance, not the complete
  source payload. This pure parser does not persist data; a future ingestion
  design must decide whether full-payload retention is needed.
- Record retrieval time without asserting that data is fresh or stale. No
  freshness threshold or source publication time is inferred.
- Treat an identifiable event with a reported empty results list as empty
  when its pagination counts are consistent. An empty event list is an
  explicit error, not proof that the event or classified finishers did not
  exist.

These are rules selected for M1-01, not approval of this draft, WP-01 or WP-03,
and not proof of independent review, integration or milestone completion.
Future classification mappings, cross-source identity, semantic availability
qualifiers and product-wide points/coverage policies remain open.

For this local normalizer, allowing an unverified result is the conservative
interpretation of the selected scope policy; it is not proof that the response
is unfiltered. The story's existing proof wording must be reconciled during
review before completion, and downstream consumers must not treat a caller
assertion as proof of source completeness.

## Concepts and identity

The following are proposed concepts, not final Python or storage schemas.

| Concept | Proposed meaning and identity |
| --- | --- |
| Season | A championship year as a positive integer. The year is a selector; the supported historical range is not assumed. |
| Race event | An event within a season, with a positive integer round, source-reported name, date and circuit. `(season year, round)` is a practical selector within a named source, not a guarantee of immutable cross-source identity. Corrections and cross-source reconciliation need policy. |
| Driver | A participant identified by an opaque source identifier plus source namespace when supplied; display names are attributes, not identifiers. |
| Constructor | The reported constructor for a result. Its source identifier and display name may be unavailable; no name-based identity is invented. |
| Race result | One source-reported entry relating an event, driver and, when reported, constructor, with reported position, status and points. Entries include non-finishers; a result is not automatically classified. |

Preserve source identifiers exactly and scope them to a non-empty source name
or stable source namespace. Source namespaces and any future cross-source
entity IDs need an approved registry/reconciliation rule. If an event or
driver cannot be identified sufficiently for the requested operation, return
an explicit error rather than fabricate an ID. A constructor without an ID
may still have a reported name.

No stable result-entry identifier or universal one-driver-per-race rule is
established here. Preserve row order as received for traceability, but do not
use an array index or a driver name as a durable identity. A future importer
must establish an evidence-backed entry key and duplicate/shared-entry policy
before persistence or deduplication.

## Observations and missingness

**Proposal:** use an observation wrapper for values that can be unavailable:

| State | Meaning |
| --- | --- |
| `not_reported` | The source did not supply the field. |
| `reported_without_value` | The source explicitly supplied a null/no-value marker. Its reason is unspecified unless separately evidenced. |
| `reported(value)` | The source supplied a value, retained without inventing a replacement. |

Keep a separately evidenced semantic qualifier, when available, to distinguish
explicitly `unknown` and `not_applicable` from an unspecified reason. Do not
infer either qualifier from an omitted or null value. An empty string is a
reported value, not automatically a null; field validation may reject it.
Preserve any reported raw text/value as source evidence even when a supported
mapping yields a semantic qualifier. Invalid present values are errors, not
missing values. A bare nullable value is a simpler alternative but cannot express all these
distinctions. The exact wrapper/API encoding is a product and implementation
decision.

## Proposed fields and invariants

| Field | Type, units and availability | Meaning / invariant |
| --- | --- | --- |
| Event name | Observed non-empty text | Source-reported label; not identity. |
| Event date | Observed calendar date, no time or timezone | Date as reported by the source. Its local/UTC interpretation must be documented by each adapter; no race time is inferred. |
| Circuit | Observed source-scoped identifier and display name | An absent identifier/name is not replaced with a guess. Whether an identified circuit is mandatory for a read model is open. |
| Driver name | Observed given/family or display text | Preserve supplied form and missingness; name order is not identity. |
| Constructor | Observed entity containing observed source-scoped identifier and display name | Absence of the entity, an unavailable ID and a reported name must remain distinguishable. |
| Reported position | Observed integer, unit: position | Preserve a source-reported `0` as `0`, not a missing value or classification. Null, omitted and a reported integer are distinct. Permitted ranges beyond the source evidence require a decision. |
| Position display | Observed text | Preserve source text or its absence separately from the numeric position; do not reinterpret a display code without an approved source mapping. |
| Points | Observed finite decimal, unit: championship points | Preserve the transmitted value without rounding or replacing missing/null with zero. M1-01 accepts signed values and exponent forms using the current adapter grammar; product-wide sign, range and scale rules remain open. |
| Source status | Observed text | Preserve the source's status text, including an explicit unknown label; do not silently map it to a more precise cause. |
| Classification | `classified`, `unclassified` or `unknown` | `unknown` unless a reliable, reviewed source-specific mapping supports another value. Do not infer it from position, finishing status or points alone. |
| Provenance | Source name and timezone-aware retrieval timestamp; source IDs and scope/coverage evidence when available | Retrieval time is not publication time or a freshness guarantee. An unavailable source timestamp stays unavailable. |

A race-event record holds its source provenance and ordered result entries;
each entry is interpreted in that provenance scope. A calendar date and a
retrieval instant have different meanings. Decimal values represent the
transmitted number exactly, not precision already lost at the provider.
Source labels are facts as reported, not claims of official correctness.

## Coverage, freshness and failures

**Proposal:** keep coverage `unverified` whenever the relevant completeness
cannot be proven. Record trusted request-scope and pagination evidence
separately. A result set consistent with an attested unfiltered single-event
request is not an independently verified complete historical or official
record; the former does not prove the latter. Partial, filtered, missing and
stale data must not be silently presented as a complete race. Whether consumers receive unverified
results with a label or an explicit error remains a decision.

Retain the actual retrieval timestamp and, when available, the requested event,
source query/scope and page evidence; do not include credentials. No source
publication time, coverage guarantee or freshness threshold is assumed. A
future consumer must distinguish no identifiable event, an identified event
with no reported rows, unavailable source data and an invalid response.
Failure handling must not create success-shaped empty data. Retention,
staleness thresholds and replacement/retry policy require approval.

## Illustrative cases

These are synthetic contract examples, not claims about particular races:

| Case | Source facts | Proposed interpretation |
| --- | --- | --- |
| Finished | Position `reported(1)`, points `reported(25)`, status `reported("Finished")` | Preserve all three facts. Classification remains `unknown` without reliable independent mapping. |
| Retired but classified | Status `reported("Retired")`; a reliable source classification signal is explicitly supplied | Preserve the status and set `classified` only if an approved mapping supports that signal. A retirement status alone does not disprove classification. |
| Unavailable | Position `reported_without_value`, points `not_reported` | Preserve the different observation states; neither is zero, nor automatically unknown or not-applicable. Classification and coverage remain `unknown`/`unverified`. |
| Explicit semantic qualifier | A supported source explicitly reports a field as not applicable | Retain its raw observation and record `not_applicable`; do not infer this from an omitted field. |

## Alternatives, decisions and implementation gap

- **Availability:** M1-01 uses the observation wrapper instead of a bare
  `T | None`. Review its external encoding and separately evidenced semantic
  qualifiers.
- **Classification:** M1-01 keeps it unknown without a reviewed mapping. Decide
  any future mapping and how consumers should handle `unknown`.
- **Coverage:** M1-01 allows unattested input but labels coverage unverified.
  Define who can attest scope and how much source metadata is retained.
- **Points:** M1-01 uses the grammar in the
  [source assessment](./jolpica-source-assessment.md), including signed and
  exponent forms. Product-wide precision, range and interpretation remain open.
- **Identity:** approve event correction/cross-source rules, entry identity,
  duplicate/shared-entry handling and which identity fields are mandatory.
- **Freshness:** set thresholds and decide how to expose stale or unavailable
  data; retrieval time alone is insufficient.

The existing [domain models](../../src/f1_platform/domain.py) and
[normalizer](../../src/f1_platform/jolpica.py) are provisional implementation,
not an approved contract. They preserve omission, explicit null and reported
values for the represented event/result fields, retain source text for
reported textual values, and label classification `unknown` and coverage
`unverified`. The implementation still requires numeric event identity and a
source driver ID; it does not represent semantic availability qualifiers or
establish stable result-entry identity. An optional caller-asserted request
context can be checked against source label, event, explicit pagination and
known filter evidence. Missing context remains unattested, and matching context
does not authenticate the source or verify coverage. Relative response
selectors are accepted only as parser compatibility without context, not as
proof of event identity. Reconcile these choices and tests after the relevant
decisions are approved.

## Evidence boundary

The [source assessment](./jolpica-source-assessment.md) links pinned primary
source documentation and implementation evidence, including nullable source
fields and limitations in classification/status. That evidence motivates
explicit availability and conservative mapping; it does not establish a
source-neutral classification rule, official completeness, freshness or
cross-provider identity.
