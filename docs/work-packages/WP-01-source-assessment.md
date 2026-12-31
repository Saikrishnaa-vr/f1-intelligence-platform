# WP-01: Jolpica F1 source assessment

## Goal

Document whether Jolpica F1 is suitable for the first race-results slice and define a bounded, repeatable source interaction plan.

## Inputs

- `docs/decisions/0001-initial-platform-shape.md`
- Jolpica F1 primary documentation: https://github.com/jolpica/jolpica-f1
- FastF1 Jolpica reference: https://docs.fastf1.dev/api_reference/jolpica.html

## Deliverable

Create `docs/architecture/jolpica-source-assessment.md` containing:

- Relevant schedule and classified-result endpoints and the essential response fields.
- Pagination behavior, request limits or fair-use guidance, and response/error behavior supported by sources.
- A recommended one-season, one-event sample and why it is useful.
- Known source limitations that could affect the race explorer, including result/status semantics.
- Provenance fields the platform should retain and how to handle unavailable or stale source data.
- Links to primary sources; distinguish verified facts from recommendations and unknowns.

## Boundaries

- Documentation only. Do not add or change application code, package dependencies, tests, or the shared domain contract.
- Only edit this brief if a clarification is needed and the declared output file.
- Do not assume historical results are official or complete without evidence from the source.

## Acceptance criteria

- A developer can implement the first read-only source adapter without guessing which endpoints or fields to use.
- Pagination, coverage limits, and failure cases are explicit.
- Every nontrivial source claim links to authoritative documentation.
