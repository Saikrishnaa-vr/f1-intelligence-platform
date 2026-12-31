# Optimization review

Review date: 2026-12-31. Scope: current bootstrap, CI, branch workflow, and M1 sequence. This is a focused design review, not a performance benchmark; the repository has no user traffic or production workload to measure yet.

## Recommendations

| Priority | Observation | Recommended action | Timing |
| --- | --- | --- | --- |
| High | GitHub Actions are pinned to version tags, not immutable commit SHAs. | Pin third-party actions to reviewed full SHAs and keep readable version comments; use dependency-supply-chain review. | Before a production release; do not make this a blocker for the first local slice. |
| High | Existing test exercises health logic, not the running ASGI HTTP boundary. | Add a small HTTP smoke/integration test when API integration work starts; ensure it verifies route, status, and response shape. | M1 API step. |
| Medium | Multiple agents can edit overlapping docs or code if they share the same checkout. | Keep one isolated branch/worktree per feature and declare file ownership. M1 planning uses a separate docs worktree. | Ongoing. |
| Medium | The first external source integration will have paging and availability failure modes. | Bound requests, set explicit timeouts, validate responses before persistence, and capture retrieval/source provenance. Add retry behavior only after defining safe retryable errors. | M1 ingestion design. |
| Medium | Persisting full source payloads alongside normalized rows could add unnecessary storage and privacy/retention work. | Decide whether replay/audit requires raw payload retention. If not, persist normalized records and source identifiers/timestamps only. | Before choosing M1 persistence. |
| Low | CI checks the full repository on each relevant push and PR. | Keep this while the project is small. Split or cache expensive suites only after CI timing shows a bottleneck; never hide required checks from PR gates. | Revisit at M2 or when CI becomes slow. |
| Low | Prediction, telemetry, retrieval, and agent work could tempt early platform infrastructure. | Stay with a modular monolith and local storage until a specific scale, isolation, or operation need is demonstrated. | Each milestone review. |

## Keep as-is for now

- No benchmark justifies a database service, queue, cache, or separate microservice.
- `uv` lockfile and CI cache already provide reproducible dependency installation with a lightweight workflow.
- The initial data scope is small enough for a straightforward idempotent ingestion path. Prefer correctness and provenance over parallelism.
- Keep one source adapter first; resolve a coverage gap before adding another provider.

## Review trigger

Revisit this document after M1 integration and after prediction evaluation. Record measured CI duration, sample data volume, ingestion duration, query latency, and the user-visible limitation before proposing infrastructure or performance work.
