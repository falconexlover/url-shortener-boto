# Service baseline

Status: proposed

Owner: unassigned
Updated: 2026-08-27

## Goal

Make the current URL-shortener scope accurate, continuously verified, and deterministic under code collisions.

## Deliverables

- Documentation and package metadata aligned with implemented behavior.
- CI running the existing test suite in a clean environment.
- Tests for generated-code collision retry and concurrent custom-code conflicts.
- Controlled service responses for all uniqueness conflicts.
- A decision on whether click counts need a read API in the test-task scope.

## Acceptance

- README, commentary, OpenAPI behavior, and tests describe the same feature set.
- The test suite passes in CI without undeclared test dependencies.
- Uniqueness conflicts never surface as an unhandled database exception.
- `STATUS.md` records verified behavior and remaining production blockers.
