# One year roadmap

See [project-plan.md](project-plan.md) for milestone exit criteria, sequencing, architecture direction, and optimization guardrails. GitHub milestones are the live status tracker; this roadmap describes the product sequence and weekly cadence.

## Goal

Deliver a portfolio-ready Formula 1 Intelligence Platform in 7–11 months, with a usable milestone at the end of each phase. The planning baseline is about 11 focused hours a week and 300–500 total hours, matching the existing project estimate. If weekly availability changes, adjust scope and dates instead of compressing validation.

## Product milestones

| Phase | Target window | Outcome |
| --- | --- | --- |
| 0. Foundation | Week 1 | Runnable API, project conventions, roadmap, and first vertical slice selected |
| 1. Data and race explorer | Weeks 2–8 | Import and validate a small set of race results; browse seasons, events, and results in a dashboard |
| 2. Prediction | Weeks 9–15 | Reproducible baseline race or lap-time model with documented evaluation and prediction UI |
| 3. Driver analytics | Weeks 16–21 | Compare drivers, derive interpretable performance features, and visualize similarity or clusters |
| 4. Telemetry and strategy | Weeks 22–29 | Inspect selected telemetry and build an explainable historical strategy analysis |
| 5. Knowledge assistant | Weeks 30–35 | Answer grounded questions over curated platform data and user-provided rules or notes, with source references |
| 6. Agent workflows | Weeks 36–40 | Orchestrate a bounded comparison/report workflow using existing platform capabilities |
| 7. Production polish | Weeks 41–44 | Monitoring, deployment, documentation, and an end-to-end portfolio walkthrough |

Phases are estimates, not commitments. We will re-estimate after the first data slice and keep the final month available for integration and quality work.

## First vertical slice

Build a race explorer that answers: **“What were the classified results for a selected race?”**

1. Use Jolpica F1 JSON endpoints for one season/event scope; defer FastF1 telemetry until the results workflow is working.
2. Define a normalized race and result model with provenance.
3. Add an ingestion command that can be safely rerun and validates source rows.
4. Expose read endpoints for seasons, events, and results.
5. Add a basic dashboard with loading, empty, and failure states.
6. Record source, retrieval time, and data coverage so users can interpret the results.

This slice establishes the data contract before prediction or assistant features depend on it.

## Weekly and daily rhythm

- Plan one user-visible weekly outcome and break it into tasks that fit a focused work session.
- Each workday: review the current outcome, implement one small step, run the checks relevant to that change, update the progress log, and leave a clear next action.
- End each week with a working demonstration, a short review of scope and risks, and the next week's target.
- Keep a lightweight progress log in `docs/progress.md`; add an entry only when work is done.
- Reserve roughly one session in five for integration, fixes, and documentation rather than new features.

## First week

| Day | Target |
| --- | --- |
| 1 | Create the runnable API foundation and agree the initial vertical slice |
| 2 | Inspect data source options and document the selected source's coverage and limits |
| 3 | Define the race/event/result data contract and sample fixtures |
| 4 | Implement parsing and validation for the selected sample |
| 5 | Add persistence and a repeatable local ingestion path |
| 6 | Expose read endpoints and demonstrate the selected race results |
| 7 | Review the slice, close gaps, update docs, and select the next weekly outcome |

## Scope guardrails

- Deliver the race explorer before adding multiple ML and AI subsystems.
- Keep the first deployment local and reproducible; introduce managed infrastructure only when the product needs it.
- Prefer one well-understood data source at first. Add another only to close a demonstrated coverage gap.
- Make predictions and assistant answers explain their data and limitations.
- Revisit phase estimates after the first usable race explorer and again after the prediction baseline.
