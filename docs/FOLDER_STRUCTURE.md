# Folder Structure and App Responsibilities

## Repository-Level Folders

| Path | Purpose |
|---|---|
| `config/` | Django project configuration, URL routing, ASGI/WSGI entry points, Celery app, logging |
| `hosts/` | Host identity and Google OAuth/credential domain |
| `bookings/` | Booking and calendar scheduling domain |
| `on_this_day/` | Standalone third-party API experiment |
| `common/` | Reusable HTTP, email, and cache-key utilities |
| `scripts/` | Developer data exploration and mocked API scripts |
| `docs/` | Existing project and architecture documentation |
| `.github/workflows/` | GitHub Actions test workflow |
| `logs/` | Runtime log directory; `app.log` is ignored by Git |
| `venv/` | Local virtual environment; ignored by Git |

## `hosts/`

- `models/hosts.py`: custom `Host` extending `AbstractBaseUser` and `PermissionsMixin`
- `models/google_credential.py`: one-to-one Google access/refresh credential and refresh logic
- `managers.py`: email-based host and superuser creation
- `serializers.py`: callback query validation
- `google_auth.py`: OAuth state/PKCE, code exchange, ID verification, and host update
- `setup_account.py`: Simple JWT token generation
- `parse_user_data.py`: Google OIDC ID-token verification
- `tokens.py`: state/PKCE primitives
- `views.py`: Google auth/callback API views
- `urls.py`: OAuth and JWT refresh/blacklist routes
- `signals.py`: creates default `BookingConfig` when a `Host` is created
- `exceptions.py`: OAuth-specific API exceptions
- `tests/`: Factory Boy host fixtures; no current OAuth/view test module
- `migrations/`: Host and credential schema history

Missing conventional folders: no separate `services/`, `selectors/`, `repositories/`, `permissions/`, or `api/` package. OAuth logic is concentrated in `google_auth.py` rather than split into these layers.

## `bookings/`

- `models/booking.py`: booking persistence and exact interval uniqueness
- `models/booking_config.py`: host configuration, booking slug, timezone, duration/buffer/reminder, weekly availability
- `serializers/booking.py`: booking read/create fields
- `serializers/booking_config.py`: host configuration validation
- `services/booking/`: booking application service
- `services/availability/`: availability orchestration and interval algorithm
- `services/google/`: Google API client and response parser
- `services/weekly_available/`: database weekly availability and parser
- `views/`: DRF public and host-protected endpoints
- `urls/`: public booking and host settings routes
- `celery_tasks/`: background task implementations
- `tasks.py`: re-export façade for task imports
- `templates/bookings/emails/`: HTML/text confirmation and reminder emails
- `tests/`: model, serializer, and scattered service/task directories
- `filters.py`: no active implementation; not wired into views
- `http_service.py`: no active HTTP implementation found
- `exceptions.py`: booking API exceptions
- `admin.py`: placeholder
- `migrations/`: booking schema history

Missing conventional folders: no `api/`, `permissions/`, `selectors/`, or `repositories/` packages. A few folders with service-like responsibilities are already present, but not every app follows the same structure.

## `on_this_day/`

- `models.py`: empty
- `views.py`: empty
- `services/today.py`: external API call and random event selection
- `tests/test_today_event.py`: mocked HTTP test
- `tests/mockups.py`: large static API fixture

This app is not registered in the project URL configuration. It should be described as experimental, not as a public product feature.

## `common/`

- `http.py`: shared `requests.request` wrapper
- `email.py`: HTML/text email rendering
- `cache_keys.py`: cache key helper methods

The package exists to reduce repeated infrastructure calls, although some code bypasses helpers or uses inconsistent key construction.

## `scripts/`

Contains manual experiments for calendar listing and availability mocking. These are development utilities, not production entry points.

## `docs/`

Contains project overview and availability algorithm notes, plus the architecture/API/folder review documents generated for this repository review.

## Architecture Choice

The layout is appropriate for the current Django monolith: domain apps own models and HTTP features, services isolate non-trivial workflows, and common infrastructure is shared. It avoids over-engineering by not introducing a separate domain package or repository framework.

The trade-off is that separation is inconsistent. Some infrastructure logic is still in services, views contain host lookup logic, and cache keys/configuration are duplicated. A senior-engineer refactor should preserve app boundaries and add interfaces gradually rather than introducing a full framework.
