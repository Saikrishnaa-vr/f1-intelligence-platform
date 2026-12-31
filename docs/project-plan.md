# Project plan

## Product goal

Build a portfolio-ready Formula 1 intelligence platform in roughly 7–11 months. The platform should help a user explore historical race outcomes, compare drivers, inspect selected telemetry, reason about strategy, and receive grounded analysis with visible source limitations.

The product's first promise is deliberately narrow: **show trustworthy classified results for a selected race**. Prediction, telemetry, retrieval, and agents depend on a stable data foundation and should not delay this first usable slice.

## Current state

- Foundation milestone M0 is complete and closed in GitHub.
- The repository contains a runnable FastAPI scaffold, `/health`, Python tooling, CI, and protected `validate` and `main` branches.
- M1 is active. Copilot has started `feat/race-result-normalizer` for the first source-neutral race result contract and Jolpica mapping slice.
- No database, frontend, model, telemetry pipeline, hosted runtime, or production `main` branch exists yet. Those are future milestone work, not current capabilities.

## Milestone map

GitHub milestones are the live status tracker. Dates are planning targets from the current baseline; they are not delivery commitments. Re-estimate scope and dates at each milestone review.

| Milestone | Target | Outcome | Exit evidence |
| --- | --- | --- | --- |
| [M0 — Foundation](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/milestone/1) | 2027-01-07 | Runnable scaffold and delivery workflow | Repo and checks work; branch policy, quality pipeline, roadmap, and first slice are recorded. **Closed.** |
| [M1 — Race data explorer](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/milestone/2) | 2027-02-25 | Browse a bounded set of historical race results | Source coverage and normalized contract are documented; repeatable ingestion validates/stores a sample; API and dashboard show season/event/results, provenance, and loading/empty/error states; demo and tests pass. |
| [M2 — Prediction baseline](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/milestone/3) | 2027-04-15 | One reproducible race or lap-time prediction | Evaluation split avoids leakage; baseline, metrics, limitations, inference API/UI, and reproducibility are demonstrated. |
| [M3 — Driver analytics](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/milestone/4) | 2027-05-27 | Interpretable driver comparison | Metric definitions, eligibility rules, season-aware comparisons, missing-data handling, and understandable visual output are covered. |
| [M4 — Telemetry and strategy](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/milestone/5) | 2027-07-22 | Explainable analysis of selected historical sessions | Session/source coverage is recorded; telemetry inspection and a repeatable strategy analysis show limitations and provenance. |
| [M5 — Knowledge assistant](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/milestone/6) | 2027-09-02 | Grounded answers over curated data and user-provided notes | Answers cite source records; unsupported requests get a clear fallback; a small evaluation set measures answer grounding. |
| [M6 — Agent workflows](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/milestone/7) | 2027-10-07 | One bounded comparison/report workflow | Workflow composes existing product capabilities with explicit inputs/outputs, timeouts, failure handling, provenance, and end-to-end coverage. |
| [M7 — Production polish](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/milestone/8) | 2027-11-04 | Portfolio-ready release and walkthrough | Reproducible deployment, operational signals, critical end-to-end journey, setup/runbook docs, dependency/security review, and recorded demo are complete. |

Close a milestone only when its exit evidence is available, its documentation and progress log are current, and remaining items have been moved to a clear follow-up milestone or issue. Do not close a milestone based on code completion alone.

## M1 feature order

M1 is one user-facing result explorer delivered through small feature branches. Keep each item independently reviewable and update its acceptance criteria before starting if source evidence changes the scope.

1. **Contract and normalization (in progress):** define season, event, driver/constructor references, classified result, status, and provenance; parse one Jolpica-compatible result payload into domain models using fixtures.
2. **Source assessment and sample selection:** verify endpoint fields, paging, limits, coverage, and result semantics against primary source documentation; pick one useful season/event sample.
3. **Repeatable ingestion:** fetch the bounded sample with timeouts and clear errors; validate before persistence; make reruns idempotent and preserve retrieval/source metadata.
4. **Local persistence and read API:** choose the smallest storage approach that supports repeatable local development; expose season, event, and result reads with explicit empty and not-found behavior.
5. **Race explorer UI:** select season/event and read classified results; support loading, empty, partial-data, and recoverable error states and accessible narrow layouts.
6. **Integration review:** exercise the real end-to-end question, resolve data gaps, update docs, and close M1 only after demonstration and checks.

Dependencies: the parser contract precedes ingestion; source assessment informs ingestion and status meaning; persistence precedes API; API contract precedes UI. Source research and UI specification may proceed in separate worktrees, but implementation must use the reviewed contract.

## Architecture direction

Keep a small modular monolith until an observable need justifies more. The intended first-slice flow is:

```text
Jolpica JSON → source adapter and validation → source-neutral domain model → local persistence → read API → dashboard
```

Keep provider mapping separate from business/domain types. Store provenance and source IDs at ingestion. A later FastF1 adapter can serve timing and telemetry while reusing race/session identifiers where evidence supports the mapping. Prediction and assistant answers should preserve data lineage and explain uncertainty.

## Scope and optimization guardrails

- Start with one provider and a bounded season/event sample. Add a second source only to fill a measured coverage gap.
- Do not use a vector database, distributed services, cloud infrastructure, agent framework, or separate warehouse until a concrete requirement and an operational benefit are recorded.
- Keep raw source payloads only if they materially improve auditability or reprocessing; otherwise retain normalized data plus source identifiers, retrieval time, and a documented refresh policy.
- Make ingestion repeatable and incremental before optimizing throughput. Measure data volume and local query latency before choosing heavier storage.
- Evaluate prediction with temporal splits and a simple baseline before considering complex models.
- Add telemetry only for selected sessions first; document coverage and missing channels rather than promising universal coverage.
- Treat freshness, missing data, and uncertain source semantics as product-visible facts.
- See [optimization-review.md](optimization-review.md) for current repository-specific recommendations and review triggers.

## Weekly operating rhythm

- Pick one demonstrable outcome for the week and break it into reviewable feature branches.
- Start each workday from the milestone's next step; finish with relevant checks and a concise progress entry when an outcome is done.
- Review scope, source coverage, and blockers at the end of each week. Reserve regular time for integration, fixing, and docs.
- Re-estimate after M1 and M2 with actual hours and data-source constraints; reduce scope instead of compressing validation.

## Project decisions and open questions

- Architecture decision 0001 selects FastAPI and Jolpica for the initial historical result slice; it leaves local persistence open until ingestion needs are concrete.
- M1 must establish which result statuses are source-defined, what “classified” means for this product, how duplicate or revised source data is handled, and the refresh policy.
- Before M2, choose a prediction target with enough historical coverage and define the prediction cutoff so features cannot include future information.
- Before deployment, decide expected users, data refresh needs, cost budget, and whether authentication is required. Do not assume a public multi-user service.
