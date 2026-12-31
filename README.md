# Formula 1 Intelligence Platform

An evolving platform for exploring Formula 1 race data, comparing driver performance, predicting race outcomes, and supporting strategy decisions.

## First milestone

The initial slice establishes a Python API that can run locally. The first product milestone will add a curated race data path and a dashboard that can answer a small, concrete question reliably before we expand into prediction, driver analytics, and AI workflows.

## Run locally

Requires Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```powershell
uv sync
uv run uvicorn f1_platform.main:app --reload --app-dir src
```

Then open `http://127.0.0.1:8000/docs` for the API explorer or `http://127.0.0.1:8000/health` for the health response.

## Project notes

- [Project plan, milestone exits, and optimization guardrails](docs/project-plan.md)
- [Development and coding-agent workflow](docs/development-workflow.md)
- [One year roadmap and daily workflow](docs/roadmap.md)
- [Architecture overview and current boundaries](docs/architecture/overview.md)
- [Optimization review and follow-up triggers](docs/optimization-review.md)
- [Branching and environment promotion](docs/branching.md)
- [Milestone progress log](docs/progress.md)
- [Architecture decision 0001: initial platform shape](docs/decisions/0001-initial-platform-shape.md)

## Product direction

The long-term platform combines race data ingestion and validation, prediction, driver analytics, telemetry and strategy analysis, a knowledge assistant, agent workflows, monitoring, and a dashboard. We will build these as incremental product slices and keep each milestone runnable.
