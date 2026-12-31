# Parallel work packages

These packages prepare independent design inputs for the first race explorer slice. Each can be handled in a separate VS Code Copilot chat using the matching custom agent in `.github/agents/`.

## How to run them in parallel

1. Open one Copilot Agent chat per package and select its matching F1 custom agent.
2. Ask it to complete the matching `WP-*.md` brief.
3. Use separate Git worktrees if multiple chats will edit files at the same time. The package outputs are distinct, but separate worktrees prevent accidental overlap.
4. Review and merge the three documents before implementation. The dashboard brief must avoid assuming exact field names until the data contract is reviewed.
5. Use the agreed contract and source assessment to write implementation packages for backend, ingestion, and UI.

## Packages

| Package | Agent | Output | Relationship |
| --- | --- | --- | --- |
| [WP-01 Source assessment](WP-01-source-assessment.md) | F1 Source Research | `docs/architecture/jolpica-source-assessment.md` | Independent |
| [WP-02 Data contract](WP-02-data-contract.md) | F1 Data Contract | `docs/architecture/race-results-contract.md` | Independent; becomes the implementation contract |
| [WP-03 Dashboard spec](WP-03-dashboard-spec.md) | F1 Dashboard Planner | `docs/product/race-explorer-dashboard.md` | Independent design; exact fields depend on WP-02 review |

These are design tasks, not permission to implement production code. Keep code changes for the next coordinated slice after the documents are reviewed.
