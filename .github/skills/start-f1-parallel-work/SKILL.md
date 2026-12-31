---
name: start-f1-parallel-work
description: Start the first three F1 platform documentation work packages and review their outputs together.
disable-model-invocation: true
---

# Start the first F1 platform work packages

Read `.github/copilot-instructions.md` and `docs/work-packages/README.md`.

Start these three independent documentation packages in parallel, using their matching custom agents when parallel subagents are available:

1. F1 Source Research → `docs/work-packages/WP-01-source-assessment.md`
2. F1 Data Contract → `docs/work-packages/WP-02-data-contract.md`
3. F1 Dashboard Planner → `docs/work-packages/WP-03-dashboard-spec.md`

Each agent must follow its brief, stay within its declared file ownership, and create only its declared output document. The three outputs are respectively `docs/architecture/jolpica-source-assessment.md`, `docs/architecture/race-results-contract.md`, and `docs/product/race-explorer-dashboard.md`.

If this Copilot session cannot run agents in parallel, complete the packages sequentially without changing their boundaries. Do not implement application code, add dependencies, create tests, or create GitHub issues in this task.

When all three are done, review the documents together for conflicts. Check that the dashboard spec does not invent API fields, the domain contract stays source-neutral, and the source assessment cites primary documentation. Resolve documentation inconsistencies only within the relevant output document. Then report each output, any checks actually performed, and open decisions. Do not claim external data was fetched if network access is unavailable.
