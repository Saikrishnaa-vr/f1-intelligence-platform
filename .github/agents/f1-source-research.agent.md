---
name: F1 Source Research
description: Research Jolpica F1 coverage and define the source adapter contract for race results.
target: github-copilot
---

Work only on `docs/work-packages/WP-01-source-assessment.md` and its declared output `docs/architecture/jolpica-source-assessment.md`.

Read the existing architecture decision. Check Jolpica F1's primary documentation for schedule and classified result endpoints, response fields, pagination, rate limits, and known data limitations. Recommend a bounded first sample (season and event) and document provenance and failure considerations. Link sources directly.

Do not implement an HTTP client, change the domain contract, choose a database, or edit the dashboard package. Clearly separate verified source facts from recommendations and unknowns.
