# Overall Review

## Scores

| Area | Score | Basis |
|---|---:|---|
| Backend engineering | 6.5/10 | Useful Django service structure, transactions, Celery, caching, but substantial correctness gaps |
| Architecture | 6/10 | Modular monolith with clear app boundaries, but inconsistent Clean Architecture/service separation |
| API design | 5.5/10 | Core routes exist and JWT/OpenAPI are used, but PATCH bug, weak responses, missing validation, and missing resources |
| Testing | 5/10 | 20 collected tests pass; coverage is concentrated on models/config and contains weak assertions |
| Documentation | 6/10 | Existing docs are a start, but README/dependency/API setup gaps and roadmap items were previously overstated |
| Readability | 6.5/10 | Generally understandable names and service organization, but typos, unused imports, and inconsistent formatting |
| Production readiness | 3/10 | SQLite, hard-coded Redis, missing dependency manifest, broken calendar/settings paths, secrets, and weak reliability |
| Portfolio quality | 6.5/10 | Strong conceptual project and recognizable engineering features, but needs polish, bug fixes, and honest limitations |

## Roadmap to 10/10

### Phase 1 — Correctness

1. Add and pin a dependency manifest.
2. Add `.env.example` and rotate credentials.
3. Split development/test/production settings.
4. Add PostgreSQL, Redis, and configurable Celery settings.
5. Fix settings PATCH, retrieve view, calendar task, and cache-key bugs.
6. Remove or finish the On This Day experiment.
7. Enforce booking duration and valid datetime ordering.
8. Fix overlap validation and timezone normalization.

### Phase 2 — Reliability

1. Add retry/backoff/timeout policies.
2. Make Celery tasks idempotent.
3. Define task exception and monitoring behavior.
4. Add transaction and select-lock test cases.
5. Add OAuth and Google API integration tests using mocks.
6. Add API tests for public booking and host-only resources.
7. Add cancellation and idempotency keys.

### Phase 3 — API and Architecture

1. Create weekly availability CRUD endpoints.
2. Add pagination/filter/search/ordering consistently.
3. Standardize route names and JSON response bodies.
4. Introduce selectors or query services for database-heavy reads.
5. Introduce repository/interfaces only where external service boundaries justify them.
6. Centralize cache keys and TTL configuration.
7. Centralize error handling and API error schemas.

### Phase 4 — Security and Operations

1. Configure CORS, throttling, security headers, HTTPS, and CSRF policy.
2. Encrypt or otherwise protect OAuth refresh credentials.
3. Add structured logging and remove sensitive payloads.
4. Add Sentry or equivalent monitoring.
5. Add health checks and readiness/liveness endpoints.
6. Add Docker and Docker Compose for Django, PostgreSQL, Redis, and Celery.
7. Add deployment and backup/restore documentation.

### Phase 5 — Portfolio Presentation

1. Add architecture and API diagrams to the README.
2. Add screenshots or a short demo video.
3. Add a license.
4. Publish test and coverage badges with a working CI pipeline.
5. Add a clear “implemented vs. planned” section.
6. Include migration history and data model documentation.
7. Add a live demo only after deployment/security work is complete.
