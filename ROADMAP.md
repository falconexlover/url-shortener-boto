# URL Shortener roadmap

Last reviewed: 2026-08-27

## Project direction

This FastAPI and SQLite test-task service creates generated or custom short codes, redirects them, updates targets, deletes links, and counts redirects. The near-term goal is a well-documented, reproducibly verified small service; scaling work remains conditional on adoption.

## Priorities

1. **Documentation truth** — reconcile `COMMENT.md` with the implemented custom-code, update, and delete endpoints; correct placeholder package metadata.
2. **Continuous verification** — run the current API and service tests in CI with supported dependency versions.
3. **Conflict correctness** — handle concurrent generated/custom code creation without leaking database integrity errors; define retry and `409` behavior.
4. **Useful statistics** — expose the existing click count through a documented read API and decide whether aggregate counts are sufficient.
5. **Abuse controls** — decide URL policy, rate limits, code reservation rules, expiry/deactivation, and authorization for management operations.
6. **Production gate, if adopted** — only then evaluate migrations, PostgreSQL, caching, observability, backup/restore, deployment, and load targets.

## Explicit non-goals

- SQLite and a single-process deployment are acceptable for the current test-task scope.
- A UI, user accounts, Redis, and distributed deployment require a product decision.
