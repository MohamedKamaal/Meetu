# Missing Improvements: Senior Backend Review

## Ranked by Importance

### 1. Remove and rotate exposed credentials

The workspace contains a populated `.env` with Google OAuth, SMTP, and Django secrets. Although `.env` is ignored by Git, credentials must be revoked/rotated if the file or history has ever been shared. Add `.env.example` and scanning/documentation.

### 2. Add a reproducible dependency manifest

No `requirements.txt`, `pyproject.toml`, Pipfile, Poetry, or uv lock file exists. The GitHub Actions workflow references `requirements.txt`, so CI cannot currently install dependencies.

### 3. Fix settings/profile bug and environment parity

- Settings are hard-coded to SQLite.
- CI provides PostgreSQL and Redis variables, but settings do not consume `DATABASE_URL` or `REDIS_URL`.
- Redis cache and Celery URLs are hard-coded to localhost.
- Email settings combine SMTP defaults with the current `.env`.
- `DEBUG=true` changes cache and Celery behavior silently.

### 4. Fix current booking/settings/calendar defects

- `HostBookingConfigRetrieveUpdateAPIView.patch()` passes `request.user` instead of `request.user.booking_config`.
- Retrieve view sets `serializer` instead of `serializer_class`.
- `create_google_calendar` passes a credential ID to `GoogleCalendarClient`, which expects a host.
- OAuth callback has the calendar task call commented out.
- Cache invalidation uses keys that differ from availability service keys.
- SearchFilter is imported but not enabled.

### 5. Add timezone and overlap correctness

The algorithm mixes ISO-aware data, naive `date/time`, host timezone labels, and server timezone behavior. It may generate or validate incorrect slots during DST and for non-UTC hosts. Exact interval uniqueness does not prevent overlapping intervals. Add timezone-aware interval normalization and a database constraint or lock strategy.

### 6. Add comprehensive tests

At the repository baseline, 20 tests pass, but:

- Serializer tests return booleans instead of assertions.
- There are no API endpoint tests.
- There are no OAuth tests.
- Google Calendar client/parser tests are not collected.
- Celery tasks are not meaningfully tested.
- Booking service and availability service behavior lack focused integration coverage.
- No concurrency or transaction tests exist.

### 7. Improve security

- Add throttling/rate limiting.
- Configure CORS explicitly.
- Use HTTPS and production security settings.
- Remove token payload logging.
- Store refresh tokens securely; `CharField(max_length=200)` may not match longer provider values.
- Consider refresh-token encryption at rest.
- Add OAuth `error_description` handling and stable error responses.
- Add booking endpoint abuse controls.
- Add CSRF/CORS and cookie guidance when a browser frontend is added.

### 8. Improve API design

- Return structured JSON for booking creation.
- Add pagination to booking lists.
- Use status 409 for conflicts.
- Add request/response OpenAPI examples and response classes.
- Make route and view naming consistent.
- Add weekly availability CRUD.
- Add booking cancellation and deletion.
- Add idempotency for booking creation.
- Expose availability at one clear canonical route.

### 9. Improve Celery and email reliability

- Add retry configuration/backoff for external APIs.
- Prevent invalid recipient values from silently sending no email.
- Add task idempotency.
- Add Celery Beat schedule if recurring work is intended.
- Avoid ETA times already in the past.
- Add task tracking/monitoring.
- Queue follow-up work with serializable IDs and no lambda post-commit dependency.

### 10. Improve performance

- Optimize host/booking queries and add indexes for status/client host/date fields.
- Avoid fetching calendar data repeatedly.
- Centralize cache TTLs and keys.
- Reduce repeated availability calculations during booking validation.
- Add pagination and database-level ordering.
- Replace SQLite in production.

## What Looks Professional

- Clear Django app boundaries
- Custom host user model
- Separate service classes for major workflows
- PKCE OAuth implementation
- Transaction use
- Post-commit Celery scheduling intent
- Interval algorithm separated from HTTP views
- Django migration history
- OpenAPI tooling
- Docker/Redis/Celery concepts in project design
- HTML/text email templates
- Factory Boy fixtures and pytest-django setup

## What Looks Junior

- Numerous typos in names and success responses
- Debug/prototype comments left in production-adjacent code
- Some tests that return booleans instead of asserting
- Empty or placeholder apps/admin sections
- Cache key inconsistency
- Hard-coded infrastructure configuration
- No dependency manifest
- Missing API response structures and validation at several edges
- A few commented-out implementations
- Live `.env` and real-looking credentials in the workspace

## Missing Documentation

- No README before this review
- No `.env.example`
- No license
- No Docker setup
- No deployment guide
- No data model diagram
- No API examples/request schemas
- No Celery worker instructions in a managed environment
- No test coverage report or coverage target
- No architecture decision records
