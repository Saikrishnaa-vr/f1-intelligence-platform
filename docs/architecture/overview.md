# Architecture overview

## Current implementation

The repository is a single Python package (`src/f1_platform`) with a FastAPI app and health endpoint. `uv` manages the environment. Pytest, pre-commit (Black, isort, Ruff, mypy and file hygiene), pip-audit, and GitHub Actions provide the current quality path. There is no configured database, web UI, background worker, external source adapter, model service, or production deployment yet.

## First vertical slice

```text
Jolpica API
   ↓
Source adapter (HTTP, pagination, timeout/error handling)
   ↓
Validation and mapping
   ↓
Source-neutral race/event/driver/constructor/result model + provenance
   ↓
Local persistence
   ↓
Read API
   ↓
Race explorer dashboard
```

### Boundary ownership

- **Source adapter:** owns Jolpica URLs, provider payload parsing, pagination, retries/timeouts where appropriate, and provider-specific status mapping.
- **Domain model:** owns normalized race identities, classified result meaning, explicit unknown/unavailable values, and invariants. It must not mirror provider JSON names.
- **Ingestion:** coordinates bounded retrieval, validation, idempotency, and persistence while retaining source ID and retrieval provenance.
- **Persistence:** remains local and small for M1. Choose a database only after access patterns, repeatability, and deployment needs are clear.
- **API:** exposes stable read semantics over the normalized model, including empty/not-found behavior and provenance.
- **UI:** answers one question first: “What were the classified results for a selected race?” It communicates loading, empty, partial, and recoverable failure states.

## Future growth

1. Add a prediction module over curated historical records with time-aware evaluation and a simple baseline.
2. Add interpretable driver comparisons using explicit season eligibility and missing-data rules.
3. Add a FastF1 adapter for selected session timing/telemetry. Keep telemetry coverage and source mapping separate from result facts.
4. Add grounded retrieval only after curated data and source references are stable.
5. Add one bounded agent workflow that composes existing APIs; avoid an orchestration platform until actual workflow needs demand it.

Keep these as modules inside the application until scale, isolation, or operational evidence justifies services. Preserve source lineage across transformations so analytics and assistant outputs can show where claims came from.

## Reliability and trust requirements

- Validate provider data before it enters the normalized store.
- Keep missing, unknown, and not-applicable distinct; preserve source status faithfully.
- Make ingestion safely repeatable and record source/retrieval time.
- Set explicit network timeouts and actionable errors at external boundaries.
- Test normalization with fixtures before enabling live retrieval.
- Use temporal data splits for prediction and expose uncertainty/coverage.
- Test important cross-layer paths end to end when the API, persistence, and dashboard exist.

## Open design decisions

- Local storage and schema lifecycle are intentionally open until M1 ingestion access patterns are documented.
- Define the product's “classified” rule against source semantics before finalizing read behavior.
- Decide update/revision handling and stale-data expectations before repeated ingestion.
- Decide user/authentication/deployment needs before exposing a hosted service.
- See `docs/decisions/0001-initial-platform-shape.md` and `docs/project-plan.md` for product sequencing.
