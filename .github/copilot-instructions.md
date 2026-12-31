# Copilot instructions

## Project

This is the Formula 1 Intelligence Platform, a Python 3.11+ project using FastAPI. Read `README.md`, `docs/roadmap.md`, and the relevant work package before making changes.

## Working rules

- Keep changes inside the work package's declared file ownership. Do not edit files owned by another parallel package.
- For parallel work, prefer separate VS Code chats and Git worktrees. Do not have multiple agents edit the same worktree at once.
- Keep domain models independent from external API response formats. The selected historical results source is Jolpica F1 JSON; FastF1 is deferred for timing and telemetry.
- Do not invent data fields or source coverage. Link to source documentation and state unknowns.
- Keep dependencies small and explain any new runtime dependency before adding it.
- Preserve provenance for imported data and represent unavailable values explicitly.
- Make the smallest complete change. Avoid broad scaffolding, cloud services, and AI frameworks until a milestone needs them.
- If a task's contract or dependency is unclear, write down the question and avoid silently deciding behavior that changes user-visible results.
- Do not claim commands, tests, or runtime checks passed unless they were actually run.

## Current setup constraints

- `uv` is available and manages the project Python interpreter.
- The `python` command may resolve to a Windows app alias rather than a usable interpreter.
- Dependency sync currently failed because PyPI DNS/network access was unavailable. Treat package installation and runtime verification as blocked until that changes.

## Completion notes

For each work package, summarize files changed, decisions made, evidence links, checks actually run, and open questions. Update `docs/progress.md` only when completing a real project milestone.
