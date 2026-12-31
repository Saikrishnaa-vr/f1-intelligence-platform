# Jolpica F1 source assessment

**Status: draft for review; recommendations are provisional, not approved.**
Audience: developers designing the first historical race-results adapter. This is
an assessment, not an implemented HTTP client or a claim that source data is
official or complete. The [source-neutral contract proposal](./race-results-contract.md)
is separate from this source mapping.

## Evidence and scope

The observations below refer to Jolpica repository revision
[`a4327917d7dac4e7e65d7f2496c014ac657c195c`][revision], inspected on
2026-12-31. A repository revision is not proof of the revision deployed by the
live service. Verify current documentation and behavior before using the service.
The [initial platform decision](../decisions/0001-initial-platform-shape.md)
selects Jolpica's Ergast-compatible JSON for results and defers FastF1.

For M1-01, the user selected the local normalization rules recorded in the
[contract draft](./race-results-contract.md#user-selected-m1-01-rules).
Those selections do not approve this assessment or establish the source's
official semantics or completeness.

**Source facts:** the [race endpoint][races] supports a season and round; the
[results endpoint][results] supports the same selection and additional
constructor, driver, grid, fastest-lap and status filters. Both examples use
the `api.jolpi.ca/ergast/f1/` base, with a trailing slash or `.json` as
documented in the [endpoint guide][guide]. A filtered results response can
contain only a subset of a race's rows.

**Proposed first sample:** 2023, round 9 (Austrian Grand Prix). Jolpica's
repository contains an [Ergast-compatible test fixture][sample] for this
event with `total=20`, `offset=0` and 20 result rows, including `Finished`,
`Lapped` and `Retired` status strings. This is a static test-server fixture,
not a live Jolpica capture or evidence that the historical record is official,
complete or unchanged. It is useful for exercising event identity and varied
source statuses without requiring live access.

## Proposed source interaction and response mapping

These are recommendations for a future caller; this feature performs no HTTP
request:

1. Select the season and round explicitly. For the sample, request
   `/ergast/f1/2023/9/races/` for the event and
   `/ergast/f1/2023/9/results/?limit=100&offset=0` for results. Use the
   documented custom user agent and retain the actual request path and query
   separately from the response URL, which does not include query parameters
   ([guide][guide]).
2. The provisional normalizer accepts parsed JSON, source name, a timezone-aware
   retrieval time and an optional immutable prepared-request context. The
   context accepts a non-secret source identifier, an explicit numeric
   single-race results path and a query containing only `limit` and/or
   `offset`; it does not accept a URL authority, credentials, headers, other
   parameters or duplicate parameters. Omitted query parameters are recorded
   as omitted rather than replaced with assumed defaults. Confirm that the
   returned season and round match the selected event. Do not select
   individual drivers, constructors, positions, statuses, grid positions or
   fastest laps when requesting a complete race result ([results][results]).
3. Validate the response shape and required identity fields before mapping.
   The documented common envelope is `MRData`, containing `series`, `limit`,
   `offset`, `total`, `url` and a `RaceTable`; its `Races` entries contain
   race metadata and `Results` rows ([guide][guide], [results][results]).
   Preserve the source's circuit, driver and constructor identifiers where
   provided, along with race name/date, driver/constructor names, numeric
   position, position text, points and status. Identifiers remain scoped to
   this source; names are not substitute identifiers.
4. Distinguish an omitted field, an explicit null and a reported value. Keep
   source-reported text and numeric representations available for provenance;
   never replace unavailable points or position with zero. Preserve unknown
   values rather than inventing a reason. The source-neutral proposed
   observation states and identity rules are in the
   [contract draft](./race-results-contract.md).
5. A malformed required identity or invalid value should produce a specific,
   contextual error, not a silently dropped row or a successful empty result.
   An empty `Races` list does not by itself identify an event or explain
   whether it is missing, future, unavailable or outside coverage. A
   source-neutral empty-result state requires an independently identified
   event; its exact representation is an open decision.

### Source-field caveats

- The [results documentation][results] describes position and points as
  always included. The pinned [serializer][serializer] can instead emit a
  null `position` or `positionText`, and omits `points` when its stored value
  is null. Treat this as a documentation/implementation discrepancy; neither
  the frequency nor historical coverage of such cases has been established.
- The serializer preserves a position value separately from its display text
  and derives display codes from source classification/status. Its
  [underlying classification field][model] is nullable and is not included
  as a Boolean in this response. Preserve position text and status as
  source-reported facts; leave normalized classification unknown unless a
  separately reviewed mapping provides reliable evidence.
- The source documents that, from the 2025 season, retirement and accident
  reasons are not distinguished in its statuses, and that `R` replaces the
  former `N` position-text value ([differences][differences]). Do not infer a
  more precise cause or assume that finishing and classification mean the
  same thing.
- For M1-01, the user selected the current, **not source-specified**, full-match
  grammar `-?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?` using ASCII digits; reject
  whitespace, underscores and non-finite values. Parse a
  reported value as a decimal without further rounding. The serializer
  stringifies stored values, and the [source model][model] uses a nullable
  float, so decimal parsing preserves the transmitted number, not any
  precision already lost upstream. This story's signed-value handling is not a
  sporting-rules claim; product-wide range and interpretation remain open, and
  no full grammar is promised by the source documentation.

## Pagination, completeness and provenance

At the pinned revision, `limit` defaults to 30 and has a maximum of 100;
`offset` defaults to zero. `total` is the source's count for the selected
endpoint and filters, not proof of a complete historical record
([guide][guide], [pagination implementation][pagination]). For this single
response feature, the proposed policy is to require offset zero and a
consistent count of returned result rows against `total` and `limit`; reject
or label a partial page explicitly rather than normalize it as complete.
Multi-page acquisition/assembly is outside this feature.

The source's pagination implementation includes known criteria in
`RaceTable` ([pagination][pagination]). Rejecting detectable row filters is
useful but not proof that no filter was applied: a compatible producer or
intermediary may omit or alter that metadata. Request-scope attestation must
come from the caller that made the request. Even a matching count and trusted
unfiltered request establish only consistency with that source response;
historical, official and provider coverage remain **unverified**. The pinned
views treat `fastest=0` as a no-op ([views][views]); for M1-01 the normalizer
conservatively rejects every `fastest` criterion, including that case, rather
than assuming another compatible producer has the same behavior. Use the
unfiltered results path; support for that special case is outside this slice.

When context is supplied, the provisional normalizer checks its source label
against the supplied provenance, its numeric event against the returned event,
its explicitly supplied pagination values against the response, and any
reported response URL path/query for consistency. Unknown query parameters,
including filters and credentials, are rejected without retaining their
values. An absent context remains unattested. A matching context is only
agreement among caller-provided assertions and response metadata: it does not
authenticate the source hostname, prove that a request was sent, resolve
relative selectors, or establish source coverage. The returned coverage stays
`unverified`. The caller must pass a non-secret source identifier; the
normalizer cannot determine whether an otherwise valid identifier is secretly
a credential.

The normalizer accepts documented relative selectors in response metadata as
parser compatibility when no context is supplied; this does not establish
which event an alias denotes. With context supplied, a relative response
selector is rejected as unverifiable rather than resolved from the clock or
treated as matching. Acceptance of JSON numbers and leading-zero numeric
metadata is a local compatibility choice, not an upstream guarantee.
Context paths require explicit numeric selectors; their query is the raw
prepared query string without a leading `?` or URL authority. The restrictive
path/query format, treatment of source-adjusted limits and scope attestation
policy remain provisional.

**Proposed provenance:** source name; timezone-aware retrieval timestamp;
source-scoped IDs; actual requested season/round and request scope; relevant
filters and pagination metadata; and coverage/freshness state. A retrieval
time is not the source's publication or correction time. Store no credentials
or tokens in provenance. If source availability, age, or scope cannot be
established, report it as unknown/unverified instead of filling in a value.

## Limits, failures and freshness

At this pinned revision, the [rate-limit guide][rate-limits] states that
unauthenticated requests are limited to 4 requests/second and 500/hour,
subject to change. It documents HTTP 429 and instructs callers to wait at
least the `Retry-After` seconds **when the header is supplied**. The
[endpoint guide][guide] requires an identifying custom user agent.
Token access and higher limits must not be assumed from this snapshot.

For a future client, the proposed behavior is to distinguish HTTP failures,
timeouts/network failures, invalid JSON, malformed/mismatched payloads,
empty results, partial pages and rate limiting. Use bounded timeouts and
bounded retries; respect a supplied `Retry-After`. Exact retry counts,
backoff and which other status codes are retryable are decisions, not source
guarantees. Do not turn a failure into an empty successful result or overwrite
previously validated data with a failed fetch. The precise upstream error
schema and empty/not-found behavior across endpoints are not established here.

No update cadence, correction latency, retention period, official-data status,
or acceptable freshness threshold has been verified. A cached or previously
retrieved result must retain its retrieval time and be marked stale/unverified
when the approved policy requires it; the threshold and user-facing behavior
remain open.

## Alternatives and decisions needed

- **Value absence:** M1-01 retains omitted/null/reported observations. Exact
  unknown versus not-applicable semantics still require evidence.
- **Classification:** M1-01 keeps it `unknown` without a reviewed mapping.
  This avoids unsupported conclusions but cannot by itself filter classified
  rows.
- **Coverage:** M1-01 accepts unattested scope with an `unverified` label;
  downstream consumers still need an approved display/use policy.
- **Pagination:** reject partial single responses now; a later design can
  assemble pages, with its own consistency and retry rules.
- **Empty results:** M1-01 accepts an identified event with a consistent empty
  result list, but rejects an empty event list rather than guessing its cause.
- **Identity and retention:** M1-01 preserves all accepted rows in source order
  without inventing result IDs or retaining a complete source payload.
  Persistent entry identity, deduplication and payload-retention policy belong
  to the later ingestion design.
- **Freshness:** M1-01 records retrieval time but makes no fresh/stale claim.
  A threshold and any source publication time remain unresolved.
- **Open:** product-wide points range/interpretation; stable result-entry
  identity; any classification mapping; trusted scope evidence; and
  response/error behavior outside the documented cases. Resolve these before
  declaring the source contract approved.

[revision]: https://github.com/jolpica/jolpica-f1/tree/a4327917d7dac4e7e65d7f2496c014ac657c195c
[guide]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/docs/README.md
[results]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/docs/endpoints/results.md
[races]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/docs/endpoints/races.md
[pagination]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/jolpica_api/ergastapi/pagination.py
[serializer]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/jolpica_api/ergastapi/serializers.py#L176-L217
[model]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/jolpica/formula_one/models/session.py#L124-L130
[views]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/jolpica_api/ergastapi/views.py#L119-L171
[differences]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/docs/ergast_differences.md
[rate-limits]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/docs/rate_limits.md
[sample]: https://github.com/jolpica/jolpica-f1/blob/a4327917d7dac4e7e65d7f2496c014ac657c195c/tests/fixtures/ergast_responses/results/2023%409%40results.json
