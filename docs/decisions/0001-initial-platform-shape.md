# 0001: Initial platform shape

- Status: accepted for the first milestone; revisit after the race explorer.
- Date: 2026-12-31

## Decision

Start with a Python FastAPI backend and keep the first vertical slice small: ingest a bounded set of race results, validate and normalize them, then expose them to a simple dashboard. Keep ingestion, domain models, and API boundaries explicit so prediction and analytics can reuse the same records.

Use Jolpica F1's JSON API for the first historical race-results slice. Jolpica is the community-maintained successor to Ergast and provides backwards-compatible JSON endpoints. Keep its response shape behind our own normalized domain model. Use FastF1 later for recent session timing and telemetry, where the results API does not provide the needed detail.

Use local development first. Do not add PostgreSQL, a vector database, orchestration frameworks, or cloud deployment until the first data slice establishes concrete needs.

## Why

The product vision spans data engineering, ML, retrieval, agents, and UI. A runnable API gives the project a stable starting point, while a single race-results workflow tests the most important shared foundation: trustworthy data with clear provenance.

## Consequences

- The initial API uses FastAPI and Python 3.11+.
- First source: Jolpica F1 JSON endpoints for schedule and classified race results. It is community-maintained, so ingestion must retain provenance and handle source/API failures.
- Jolpica data has limits; for example its documentation notes that post-2025 retirement and accident reasons are not distinguished. Do not treat source status values as more precise than they are.
- FastF1 is a later source for session timing and telemetry, with separate caching and coverage considerations.
- Local persistence choice remains to be evaluated when the ingestion slice is defined.
- Deployment and multi-user concerns are deferred until the local workflow works end to end.
- API health is available at `/health`; feature endpoints will be added with the race explorer.
