# Copilot instructions

## Project context

The Formula 1 Intelligence Platform is a portfolio project that will grow from a reliable race results explorer into prediction, driver analytics, telemetry and strategy analysis, a grounded knowledge assistant, and bounded agent workflows. The current application is a small Python 3.11+ FastAPI scaffold. The first product slice is historical classified race results from Jolpica F1 JSON, behind source-neutral domain models. Read `README.md`, `docs/project-plan.md`, `docs/roadmap.md`, the relevant architecture decision, and the feature's work package before coding.

## Mandatory branch workflow

For every feature or fix:

1. Check `git status` and preserve existing user changes.
2. Fetch `origin` and create a new `feat/<short-name>` branch from the latest `origin/develop`.
3. Keep one feature in one branch. Never edit `develop`, `validate`, or `main` directly. Do not create or push `main`.
4. Run relevant tests and the repository quality commands before finishing.
5. Update the feature brief/work package when scope or acceptance criteria change. Update `docs/progress.md` and close the matching GitHub milestone only after its exit criteria have been met and verified.
6. Do not push, merge, or bypass repository rules unless the user specifically asks. Report the feature branch, changed behavior, test/check results, and next step.

Promotion is `feat/*` → PR to `develop` → PR from `develop` to `validate` → QA on `validate` → PR from `validate` to production-only `main`. Direct pushes to `develop` are allowed for the owner, but feature branches and pull requests remain the normal workflow. `validate` and `main` have active GitHub rulesets.

## Engineering rules

- Keep domain models independent of external API payloads. Keep Jolpica mapping at the source boundary; FastF1 is deferred to timing and telemetry work.
- Preserve source identifiers and provenance for imported data. Represent unknown or unavailable values explicitly; never infer missing classifications.
- Inspect existing patterns and contracts before introducing abstractions, dependencies, or storage.
- Keep dependencies small. Explain a new runtime dependency and update the lock file.
- Do not add cloud services, orchestration frameworks, vector databases, or broad architecture ahead of a demonstrated milestone need.
- For data-source claims, use authoritative documentation and label assumptions and unknowns.
- Add behavior-focused tests at the cheapest useful layer. Do not claim any command passed unless it was run.
- Keep changes scoped to the assigned feature and declared files. Coordinate before touching another active worktree's files.

## Current developer environment

Use `uv` for project setup and commands. The `python` command may resolve to the Windows app alias. The bootstrap ran successfully with `uv sync --locked --group dev`; see the current README for commands. Re-check the live environment rather than relying on old environment notes.

## Completion report

Report: feature branch; acceptance criteria completed; files and behavior changed; exact commands and results; limitations or open decisions; and one clear next feature step. Only mark a milestone complete after its exit criteria and evidence are recorded in `docs/progress.md`.
