# Resume Bullets

Use only these bullets if the repository and implementation are represented accurately:

- Built a Django REST Framework scheduling backend with Google OAuth/OIDC, PKCE state validation, Simple JWT authentication, and refreshable Google credentials.
- Designed a modular booking system with host-specific configuration, public availability lookup, transactional booking creation, and database uniqueness constraints.
- Implemented Google Calendar FreeBusy integration and an interval-merging/splitting algorithm for generating meeting slots from weekly availability and busy periods.
- Developed Celery tasks for Google event and Meet-link creation, confirmation emails, and ETA-scheduled reminder emails.
- Added caching for availability, calendars, busy periods, and weekly availability using LocMemCache or Redis based on Django debug mode.
- Added pytest coverage for booking/model constraints, cascading deletes, booking URL generation, configuration validation, and mocked external-event API behavior.
- Published Swagger/ReDoc/OpenAPI documentation and GitHub Actions CI for dependency installation, migrations, formatting, and tests.
- Built HTML/text email templates for client and host confirmation/reminder notifications.

# LinkedIn Project Description

MeetU is a Django REST Framework scheduling backend that enables hosts to authenticate with Google, expose public booking links, and create appointments from Google Calendar availability. The architecture separates HTTP views, application services, serializers, ORM models, Google Calendar infrastructure, caching, and Celery tasks.

The implementation includes PKCE-based Google OAuth, OIDC ID-token verification, Simple JWT authentication, Google FreeBusy queries, weekly availability parsing, interval merging/subtraction, transactional booking creation, email workflows, and ETA-scheduled meeting reminders. The project uses SQLite for local development, Redis/Celery for background work, drf-spectacular for API docs, and Pytest/Factory Boy for tests.
