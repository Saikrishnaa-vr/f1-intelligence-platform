---
name: start-f1-feature
description: Start one bounded F1 Intelligence Platform feature on a fresh feature branch, follow repository quality gates, and leave a clear milestone handoff.
disable-model-invocation: true
---

# Start one F1 platform feature

Read `.github/copilot-instructions.md`, `docs/project-plan.md`, `docs/development-workflow.md`, and the matching milestone/work package before making changes.

Implement only the feature and acceptance criteria supplied by the user. Start by checking the working tree and existing patterns. Fetch `origin`, create a fresh `feat/<short-name>` branch from latest `origin/develop`, and stay on that feature branch. Never edit `develop`, `validate`, or `main` directly. Do not create or push `main`. Preserve user changes. For parallel work, use an isolated worktree and avoid files owned by another active task.

Make the smallest complete change, include behavior-focused tests, run relevant checks from `docs/development-workflow.md`, and update the feature brief. When the feature or milestone is complete, record the evidence, checks, limitations, and a clear next step in `docs/progress.md` and relevant docs. Do not mark a milestone complete unless its exit criteria are verified. Do not push, merge, or create a PR unless the user asks.

Finish by reporting the branch, acceptance criteria met, files changed, exact commands/results, remaining gaps, and next feature step.
