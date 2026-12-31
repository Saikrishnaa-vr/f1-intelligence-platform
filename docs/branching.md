# Branching and promotion rules

## Environments

| Branch | Purpose | Allowed promotion |
| --- | --- | --- |
| `feat/<short-name>` | Isolated feature work, branched from the latest `develop` | Pull request to `develop` |
| `develop` | Integration branch; direct pushes are allowed for the owner | Pull request to `validate` |
| `validate` | QA candidate; no direct pushes | Pull request from `develop` only |
| `main` | Production release history only; no direct pushes | Pull request from `validate` only |

## Required hosted protections

Apply active rulesets to `validate` and `main` with:

- Require a pull request before merging.
- Require `quality` and `branch-policy` status checks.
- Require the branch to be up to date before merge.
- Require all review conversations to be resolved.
- Block force pushes and branch deletion.
- Do not configure a review-count requirement for this solo project.

The branch-policy workflow verifies the promotion source branch. The quality workflow runs pre-commit, tests, and dependency audit.

## Bootstrap behavior

The remote repository was created empty. Keep the first application commit on `develop`; do not push project code directly to `main`. GitHub needs a commit to create a branch, so `main` will be created from an approved `validate` promotion when the first release is ready. At that point, set `main` as the default branch and apply the hosted rulesets before merging.

If the current GitHub plan does not allow rulesets on this private repository, keep the repository private and report the limitation. Do not change it to public without the owner's instruction.
