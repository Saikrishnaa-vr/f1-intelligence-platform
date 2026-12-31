# Work packages

Work packages hold bounded requirements and design deliverables. They support the M1 race explorer plan in `docs/project-plan.md`; they do not replace the feature branch workflow in `docs/development-workflow.md`.

## Current M1 packages

| Package | Purpose | Output | Dependencies/status |
| --- | --- | --- | --- |
| [WP-01 Source assessment](WP-01-source-assessment.md) | Verify Jolpica coverage, result semantics, pagination, limits, and failure behavior | `docs/architecture/jolpica-source-assessment.md` | Can proceed independently; informs ingestion. |
| [WP-02 Data contract](WP-02-data-contract.md) | Define source-neutral race/event/driver/constructor/result semantics | `docs/architecture/race-results-contract.md` | Contract normalization is in progress on `feat/race-result-normalizer`; reconcile the doc with code before implementation PR review. |
| [WP-03 Dashboard spec](WP-03-dashboard-spec.md) | Specify user journey and accessible loading/empty/partial/error states | `docs/product/race-explorer-dashboard.md` | Can proceed independently; exact fields depend on WP-02. |

## Rules for package work

- Read `.github/copilot-instructions.md` and the applicable package brief first.
- Create a fresh `feat/<short-name>` branch from latest `origin/develop` for code or a documentation change that will be reviewed.
- Work only in the package's declared file ownership. Use separate Git worktrees for simultaneous agents.
- Keep source facts separate from recommendations; cite primary sources for API behavior and unknown semantics.
- A documentation package is complete only when its acceptance criteria are answered, sources are recorded, and any conflict with another package is resolved or explicitly listed.
- Update the package status and `docs/progress.md` at a milestone boundary, not for every intermediate edit.

## Next implementation sequence

1. Finish the result model/normalizer and tests (current feature).
2. Review WP-01 and WP-02 together; reconcile provider fields/status semantics with the normalized contract.
3. Pick one sample event and write the ingestion brief with idempotency, provenance, timeout, and failure behavior.
4. Implement storage and read API behind the reviewed contract.
5. Finalize WP-03 against the real API contract, then implement the dashboard.
6. Integrate and verify the M1 end-to-end question before closing the GitHub milestone.
