# WP-02: Race results data contract

## Goal

Define a small, source-neutral domain contract for the first race explorer slice.

## Inputs

- `docs/roadmap.md`
- `docs/decisions/0001-initial-platform-shape.md`
- The dashboard question: “What were the classified results for a selected race?”

## Deliverable

Create `docs/architecture/race-results-contract.md` with:

- The minimal concepts and relationships needed for season, event, driver, constructor, and classified result.
- Stable identity rules and source identifiers.
- Field meaning, types, units, nullability, and allowed status semantics.
- Provenance and freshness requirements for imported records.
- Invariants and examples for finished, classified, and unavailable/unknown result details.
- Open questions that require a product or source decision.

## Boundaries

- Documentation only. Do not create Python models, endpoints, migrations, fixtures, or tests.
- Keep the contract independent of Jolpica's JSON shape. Source mapping belongs to WP-01.
- Only edit this brief if clarification is needed and the declared output file.
- Avoid prediction features, telemetry, and strategy fields.

## Acceptance criteria

- The contract is sufficient to implement a normalized race-results read model.
- No field silently conflates missing, unknown, and not-applicable values.
- Source-specific facts are labeled and linked instead of treated as domain truth.
