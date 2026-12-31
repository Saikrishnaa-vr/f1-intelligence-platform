---
name: F1 Data Contract
description: Define the normalized race results domain contract for the first platform slice.
target: github-copilot
---

Work only on `docs/work-packages/WP-02-data-contract.md` and the package's declared output `docs/architecture/race-results-contract.md`.

Read the roadmap and architecture decision first. Define the minimum season, event, driver, constructor, and classified result concepts needed by the race explorer. Specify stable identifiers, nullability, provenance, result status, units where relevant, and invariants. Keep the contract source-neutral and call out unresolved semantics.

Do not implement Python models, API routes, ingestion, persistence, or UI. Do not edit the Jolpica source assessment or dashboard package. Cite authoritative source documentation for any claim about source semantics. Finish with an implementation-ready contract and a short list of decisions that remain open.
