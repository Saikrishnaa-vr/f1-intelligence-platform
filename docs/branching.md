# Branching and promotion rules

## Environment branches

| Branch | Environment/purpose | Allowed incoming changes |
| --- | --- | --- |
| `feat/<short-name>` | Isolated feature or fix; always starts from latest `develop` | PR to `develop` |
| `develop` | Integration/development environment | Feature PRs; owner direct pushes are allowed |
| `validate` | QA environment | PR from `develop` only |
| `main` | Production release history only | PR from `validate` only |

Promotion is **feature → develop → validate → main**. `main` must contain production-ready releases only. Do not make feature commits on `main` or promote directly from `develop` to `main`.

## Create a feature branch

Start from a clean working tree and preserve any user changes:

```powershell
git status --short --branch
git fetch origin
git switch --detach origin/develop
git switch -c feat/<short-name>
git status --short --branch
```

Use one branch per feature. If another agent is working at the same time, give it a separate worktree. Do not switch or reset a worktree that contains another person's in-progress changes.

## Promotion gates

- Feature PRs target `develop`; run the `quality` workflow and review scope/acceptance criteria.
- PRs into `validate` must be from `develop`. Run quality checks and perform QA against the candidate.
- PRs into `main` must be from `validate` and represent a release that passed QA. Keep `main` production-only.
- Do not merge with failed or missing required checks. Do not force push or delete protected branches.

Active GitHub repository rulesets target both [`validate`](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/rules/30960268) and [`main`](https://github.com/Saikrishnaa-vr/f1-intelligence-platform/rules/30960276). They require a pull request, `quality` and `branch-policy` status checks, an up-to-date branch, resolved review conversations, and block force pushes and branch deletion. The required approval count is zero for this solo project; the PR and checks remain required. `branch-policy.yml` validates each promotion source branch.

## Checks

The `quality` workflow runs `uv sync --locked --group dev`, pre-commit (file hygiene, Black, isort, Ruff, mypy), pytest, and pip-audit. Run the same commands locally as described in `docs/development-workflow.md`.

## Bootstrap and production branch

The repository currently has `develop` as its default branch and `validate` as the QA branch. `main` has not been created. Create it only when the first validated production release is ready to promote from `validate`; verify the ruleset is active, then set `main` as the default branch as part of production readiness. Never push a bootstrap or feature commit directly to `main`.
