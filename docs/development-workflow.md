# Development and agent workflow

This is the operating guide for contributors, Copilot, and other coding agents. It matches the active GitHub rulesets and the `feature → develop → validate → main` promotion flow.

## Before a feature

1. Read `AGENTS.md` if present, `.github/copilot-instructions.md`, `docs/project-plan.md`, `docs/roadmap.md`, the relevant architecture decision, work package, and nearby code/tests.
2. Check `git status --short --branch`; do not overwrite or clean up changes you did not create.
3. Check the matching GitHub milestone, acceptance criteria, dependencies, and next-step note. If no clear feature exists, write a bounded brief with observable acceptance criteria before implementation.
4. Identify file ownership. Use a separate VS Code chat and Git worktree when work must run in parallel. Never let two agents edit the same worktree.

## Branch and promotion sequence

Each feature starts from the latest `origin/develop`:

```powershell
git fetch origin
git switch --detach origin/develop
git switch -c feat/<short-name>
git status --short --branch
```

Use lowercase kebab-case names, for example `feat/race-result-normalizer`. Keep the working branch isolated and make focused commits. Push the feature branch only when it is ready for review, then open a PR into `develop`.

```text
feat/<short-name> ── PR ──> develop ── PR ──> validate ── QA ──> PR ──> main
```

- `develop`: integration branch. Owner direct pushes are allowed; feature PRs remain the normal review and CI path.
- `validate`: QA candidate. No direct changes; accept promotion PRs from `develop` only.
- `main`: production history only. No direct changes; accept promotion PRs from `validate` only. Do not create or push `main` as part of feature setup.
- Do not merge around failed checks. Do not force push or delete protected branches.
- `validate` and `main` use active repository rulesets requiring pull requests, `quality` and `branch-policy`, up-to-date branches, resolved review conversations, and prohibiting force pushes/deletion. Approval count is zero for this solo project; PRs and checks are still mandatory.
- `.github/workflows/branch-policy.yml` rejects PRs to `validate` unless the head is `develop`, and PRs to `main` unless the head is `validate`.

## Quality commands

Run from the repository root. `uv` is the project environment manager.

```powershell
uv sync --locked --group dev
uv run pre-commit run --all-files
uv run pytest -q
uv run pip-audit
```

Pre-commit checks whitespace/EOF, YAML and TOML syntax, merge markers, private keys, large files, Black formatting, isort ordering, Ruff lint, and mypy typing. Add integration or end-to-end checks when behavior crosses real framework, persistence, API, or UI boundaries. Do not substitute a passing unit test for an unverified runtime path.

## Required completion handoff

Every feature/fix handoff includes:

- feature branch and PR target;
- problem and observable acceptance criteria;
- files/behavior changed and compatibility impact;
- exact tests, lint, type, audit, and runtime commands run with results;
- assumptions, limitations, and remaining risks;
- documentation/work-package updated;
- one clear next feature, its dependency, and the milestone it advances.

Do not claim a milestone is complete until the milestone exit criteria in `docs/project-plan.md` have evidence. On completion, update `docs/progress.md`, relevant architecture/product/work-package docs, and GitHub milestone status together.

## Copilot and coding-agent prompt template

```text
Read .github/copilot-instructions.md and the matching milestone/work package.
Inspect git status, fetch origin, and create a fresh feat/<short-name> branch from latest origin/develop.
Implement only the specified behavior and acceptance criteria. Follow repository patterns, add meaningful tests, update relevant feature docs, and run the documented checks. Never work directly on develop, validate, or main. Do not push, merge, or create/push main unless the user asks. Report exact changes/check results, open issues, and the next clear feature step.
```

## Practical optimization review

For each milestone, ask whether the current complexity is justified by observed product needs. Prefer one adapter, one normalized model, one local persistence choice, and one vertical user journey before introducing more providers, ML infrastructure, orchestration, or deployment services. Optimize after measuring bottlenecks. Record an architecture decision when a choice changes data ownership, source semantics, storage, public APIs, or deployment.
