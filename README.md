# MeetU

MeetU is a Django REST Framework scheduling backend for hosts who want clients to book meetings through a public link. The implemented system supports Google OAuth login, JWT authentication, host booking configuration, Google Calendar availability queries, booking creation, confirmation/reminder emails, and Celery background tasks.

> Current implementation note: this repository is a working development prototype rather than a production deployment. The settings use SQLite, eager Celery tasks in debug mode, and Redis only for the non-debug cache/broker configuration.

## Features

- Google OAuth 2.0 authorization with PKCE
- Verified Google identity parsing and JWT issuance
- JWT refresh and logout/blacklist support
- Custom Django `Host` user model
- Per-host booking configuration and UUID booking slug
- Public availability lookup and public booking creation
- Authenticated host booking history and detail retrieval
- Django serializer validation for booking configuration
- Google Calendar calendar discovery and FreeBusy queries
- Meeting slot calculation from weekly availability and busy periods
- Database-level uniqueness protection against exact duplicate host/interval records
- Celery tasks for Google event creation and email/reminder processing
- HTML and text booking confirmation/reminder templates
- Swagger/ReDoc/OpenAPI schema endpoints
- Pytest and Factory Boy test coverage for models and selected validation behavior

## Tech Stack

| Area | Technology |
|---|---|
| Language | Python 3 |
| Framework | Django, Django REST Framework |
| Authentication | Simple JWT, Google OAuth 2.0/OIDC |
| API schema | drf-spectacular |
| Database | SQLite (current settings) |
| Cache/broker | Redis configuration for non-debug mode |
| Background tasks | Celery |
| HTTP client | Requests |
| Email | Django email templates and SMTP/console backends |
| Testing | Pytest, pytest-django, Factory Boy |
| CI | GitHub Actions |

## Architecture Overview

MeetU is a modular Django monolith split into domain-focused apps:

- `hosts` owns host identity, Google credentials, OAuth callback handling, and JWT issuance.
- `bookings` owns booking configuration, bookings, availability calculation, Google Calendar operations, email tasks, and booking HTTP endpoints.
- `on_this_day` contains an experimental/standalone historical-events service and is not wired into the URL configuration.
- `common` contains shared HTTP, email, and cache-key utilities.
- `config` contains project settings, URL routing, Celery setup, and logging.

Views perform HTTP orchestration, services contain booking/availability logic, serializers validate input, models persist domain state, and Celery tasks execute follow-up work.

For detailed diagrams and data flow, see [Architecture](docs/ARCHITECTURE.md).

## Folder Structure

```text
MeetU/
├── config/                 Project settings, routing, Celery, logging
├── hosts/                  Host identity and Google OAuth
├── bookings/               Booking, availability, Google Calendar, tasks
├── on_this_day/            Standalone historical-events API experiment
├── common/                 Shared HTTP, email, cache utilities
├── scripts/                Developer utilities and mocked API data
├── docs/                   Architecture and project documentation
├── .github/workflows/      GitHub Actions CI
├── conftest.py             Shared pytest configuration
└── manage.py
```

See [Folder Structure](docs/FOLDER_STRUCTURE.md) for every app and present subdirectory.

## Installation

The repository does not currently include a `requirements.txt`, `pyproject.toml`, or Docker configuration. The existing virtual environment is not a reproducible installation source. Before using the project, add a dependency manifest and pin dependencies.

Example setup on Windows PowerShell:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install django djangorestframework django-environ djangorestframework-simplejwt drf-spectacular django-filter django-extensions celery redis requests loguru google-auth pytest pytest-django pytest-factoryboy factory-boy
python manage.py migrate
```

For Google ID-token verification, the `google-auth` package is required. Redis is required when `DEBUG=false` or when running a Celery broker/worker locally.

## Environment Variables

Create a local `.env` file. Do not commit credentials.

| Variable | Required | Purpose |
|---|---:|---|
| `SECRET_KEY` | Yes | Django secret |
| `DEBUG` | Yes | Enables locmem cache and eager Celery in debug mode |
| `ALLOWED_HOSTS` | Yes | Comma-separated Django hosts |
| `BASE_URL` | Yes | OAuth configuration base |
| `FRONTEND_URL` | Yes | OAuth redirect and public booking-link base |
| `GOOGLE_CLIENT_ID` | Yes | Google OAuth client ID |
| `GOOGLE_CLIENT_SECRET` | Yes | Google OAuth client secret |
| `EMAIL_BACKEND` | No | Defaults to SMTP |
| `EMAIL_HOST` | No | SMTP host |
| `EMAIL_PORT` | No | SMTP port |
| `EMAIL_HOST_USER` | No | SMTP username |
| `EMAIL_HOST_PASSWORD` | No | SMTP password |
| `EMAIL_USE_TLS` | No | SMTP TLS flag |
| `DEFAULT_FROM_EMAIL` | No | Sender address |

Example:

```dotenv
SECRET_KEY=replace-with-a-local-secret
DEBUG=true
ALLOWED_HOSTS=127.0.0.1,localhost
BASE_URL=http://127.0.0.1:8000
FRONTEND_URL=http://127.0.0.1:3000
GOOGLE_CLIENT_ID=replace-me
GOOGLE_CLIENT_SECRET=replace-me
EMAIL_BACKEND=django.core.mail.backends.console.EmailBackend
```

## Running Locally

```powershell
python manage.py migrate
python manage.py runserver
```

API documentation:

- Swagger UI: `http://127.0.0.1:8000/api/docs/`
- ReDoc: `http://127.0.0.1:8000/api/redoc/`
- OpenAPI JSON: `http://127.0.0.1:8000/api/schema/`

Debug mode executes Celery tasks eagerly; Redis, a Celery worker, and Celery Beat are not required for local eager execution. For normal asynchronous behavior:

```powershell
# Terminal 1
redis-server
# Terminal 2
celery -A config worker -l info
```

Celery Beat configuration is present in the roadmap only; no beat schedule is defined in the current code.

## Running Tests

The suite currently collects 20 tests and passes 20 at the repository baseline, although 11 serializer test cases emit `PytestReturnNotNoneWarning` and do not assert the expected result.

```powershell
pytest
pytest --collect-only
```

The CI workflow is configured to use PostgreSQL and Redis, but the current Django settings do not read `DATABASE_URL` or `REDIS_URL`; they remain SQLite and fixed Redis URLs.

## API Documentation

See [API Documentation Review](docs/API.md) for every implemented route, authentication requirement, payload, response, and known validation gaps.

### Authentication endpoints

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/google/auth` | Returns a Google OAuth authorization URL |
| `GET` | `/google/callback?state=&code=` | Exchanges the authorization code and returns JWTs |
| `POST` | `/refresh-token/` | Refreshes an access token |
| `POST` | `/logout/` | Blacklists a refresh token |

### Booking endpoints

The project mounts booking routes at `/hosts/`.

| Method | Path | Authentication |
|---|---|---|
| `GET` | `/hosts/{booking_slug}/` | Public |
| `POST` | `/hosts/{booking_slug}/book/` | Public |
| `GET` | `/hosts/settings/` | JWT |
| `PATCH` | `/hosts/settings/` | JWT |
| `GET` | `/hosts/bookings/` | JWT |
| `GET` | `/hosts/bookings/{id}/` | JWT |

## Authentication Flow

1. The client calls `GET /google/auth`.
2. The backend creates a random state and PKCE verifier, caches the verifier under `state:<state>`, and returns a Google authorization URL.
3. Google redirects to `FRONTEND_URL/google/callback`.
4. The frontend sends `state` and `code` to `GET /google/callback`.
5. The backend retrieves and deletes the cached verifier, exchanges the code, verifies the Google ID token, validates a verified email, and creates or updates the `Host`.
6. Host and Google credential records are updated in a database transaction.
7. Simple JWT refresh and access tokens are returned to the caller.

No plain-password login endpoint is implemented.

## Booking Flow

1. The public client resolves a `Host` from `booking_slug`.
2. `AvailabilityService` retrieves calendar IDs, FreeBusy data, and weekly availability.
3. Busy periods are grouped, sorted, merged, subtracted from free periods, and split into meeting-duration slots.
4. The client submits `client_username`, `client_email`, `start_datetime`, and `end_datetime`.
5. `BookingService` recomputes availability, locks the host row, verifies that the exact interval exists, and creates the booking.
6. On transaction commit, cache entries are invalidated and Celery tasks are enqueued for event creation and emails.
7. Reminder tasks are scheduled with a Celery ETA.

## Google OAuth Flow

The implementation uses PKCE, cached state, Google token exchange, Google OIDC ID-token verification, and refresh-token storage. The callback requires `state`, `code`, and rejects a Google-provided `error`.

The OAuth service contains a calendar-creation helper and a calendar task, but the task is not invoked from the callback because `transaction.on_commit` block is commented out. Therefore Google Calendar creation is not currently part of the live callback flow.

## Google Calendar Integration

Implemented operations:

- List calendars
- Query FreeBusy
- Refresh an expired Google access token
- Create an event/Google Meet conference
- Parse event IDs and meeting URLs
- Cache calendar and busy-time responses

The calendar client also includes a dedicated MeetU calendar creation method. The existing calendar-creation task has a constructor/type mismatch and should not be considered production-ready.

## Background Tasks (Celery)

Four shared Celery tasks exist:

- `create_booking_event`
- `send_confirmation_email`
- `send_reminder_emails`
- `create_google_calendar`

Booking confirmation and reminder tasks use `autoretry_for=(Exception,)` with three retries. The create-event task is also configured for three retries. Tasks that receive missing booking IDs return instead of raising.

Debug mode uses eager execution and an in-memory result backend.

## Design Decisions

- Modular Django app boundaries separate host identity from scheduling.
- Service classes keep calendar and availability workflows out of DRF views.
- Database constraints complement application-level booking checks.
- `transaction.atomic()` protects host-row updates and booking creation.
- `transaction.on_commit()` is used to trigger follow-up work after a successful booking in development code.
- LocMemCache is used in debug mode; RedisCache is used in non-debug mode.
- Celery ETA scheduling supports reminder delivery relative to meeting start.
- Loguru logs HTTP, cache, availability, and service activity.

## Future Improvements

- Add a pinned dependency manifest and locked environment
- Repair the settings, calendar task, PATCH settings view, and cache-key consistency bugs
- Add PostgreSQL configuration via environment variables
- Add Redis/Celery deployment configuration
- Complete weekly-availability CRUD endpoints
- Add booking cancellation and deletion
- Add timezone conversion and overlap-safe booking logic tests
- Add API, integration, OAuth, Celery, and concurrency tests
- Add idempotency and booking request locks
- Add pagination, throttling, CORS, security headers, and OpenAPI examples
- Add Docker, environment-specific settings, deployment documentation, and monitoring
- Remove secrets from local or repository history if they have been committed
- Add a license

## Screenshots

Screenshots are not available in the repository.

Suggested portfolio captures:

1. Swagger UI showing the implemented routes
2. Google OAuth consent/return flow
3. Public availability response
4. Booking creation response
5. Django admin or database view of host/bookings
6. Celery worker processing confirmation and event tasks

## License

No `LICENSE` file is present. The project should not be described as an open-source licensed project until one is added.
