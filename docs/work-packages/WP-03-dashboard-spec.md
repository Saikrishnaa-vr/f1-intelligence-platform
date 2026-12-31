# WP-03: Race explorer dashboard specification

## Goal

Specify the first user-facing race explorer without depending on unreviewed backend field names.

## Inputs

- `README.md`
- `docs/roadmap.md`
- The first vertical slice: show classified results for a selected race.

## Deliverable

Create `docs/product/race-explorer-dashboard.md` with:

- Target user and the primary question the screen answers.
- A short flow from choosing season/event to reading classified results.
- Conceptual information shown for each result, without inventing exact API field names.
- Loading, empty, partial-data, and recoverable error states.
- Keyboard, screen-reader, color contrast, and narrow-screen considerations.
- Acceptance criteria that can later guide component and end-to-end tests.
- A concise out-of-scope list for this first dashboard.

## Boundaries

- Documentation only. Do not implement frontend components, API contracts, or mock backend responses.
- Do not include predictions, telemetry, chat, strategy, or live race features.
- Exact field names must be reconciled with WP-02 before implementation.
- Only edit this brief if clarification is needed and the declared output file.

## Acceptance criteria

- A frontend developer can implement the screen and its user states without needing to make product decisions.
- Acceptance criteria describe observable user behavior rather than component internals.
- The screen remains understandable when data is partial or unavailable.
