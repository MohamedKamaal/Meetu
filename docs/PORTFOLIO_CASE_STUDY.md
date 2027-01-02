# MeetU — Portfolio Case Study

## Project Summary

MeetU is a backend scheduling platform that allows a host to connect Google Calendar and publish a unique booking link. Clients can retrieve available meeting times and reserve an interval without creating an account.

The repository is a Django REST Framework monolith with Google OAuth, JWT authentication, calendar availability calculation, Celery jobs, and transactional booking creation.

## Problem

Scheduling meetings typically requires repeated messages to agree on a time. MeetU addresses this by exposing host availability and creating a confirmed booking directly through an API.

The implementation is intended to serve interviews, consulting, clinics, and other appointment workflows while keeping client authentication out of the booking flow.

## Requirements Implemented

- Host Google sign-in
- JWT access and refresh authentication
- Host-specific booking settings
- Public availability lookup using a UUID booking slug
- Public booking creation
- Weekly availability configuration in the data model
- Google Calendar and FreeBusy integration
- Meeting-duration slot generation
- Confirmation and reminder emails
- Background event/email processing
- Host-only booking listing/detail access
- OpenAPI/Swagger/ReDoc documentation

## Challenges

### Availability Calculation

The project calculates free periods by merging weekly availability, grouping busy intervals by date, sorting and merging busy periods, subtracting conflicts, and splitting remaining periods into meeting-sized slots.

### Third-Party OAuth

Google OAuth required PKCE state, secure verifier caching, ID-token verification, refresh-token handling, and JWT issuance.

### Booking Consistency

Booking creation recomputes availability and uses a transaction and host row lock. Exact duplicate intervals are protected by a database constraint.

### External API and Background Work

Google event creation and email delivery are represented as Celery tasks so the HTTP response is not directly coupled to these operations.

## Architecture

The project uses a modular Django monolith:

- `hosts` for identity and credentials
- `bookings` for scheduling and external calendar operations
- `on_this_day` for an isolated third-party API experiment
- `common` for shared infrastructure

DRF views handle HTTP concerns, services coordinate workflows, serializers validate inputs, Django models persist state, and Celery executes follow-up work.

## Interesting Implementation Details

- OAuth state and PKCE verifier are stored in Django cache
- Google OIDC ID tokens are cryptographically verified
- Google credentials refresh expired access tokens automatically
- Weekly availability is parsed and merged by weekday
- Availability slots are computed by subtracting busy periods from free periods
- Booking follow-up tasks are scheduled after database commit
- Confirmation/reminder emails support HTML and text templates
- Host and credential updates are wrapped in an atomic transaction
- Booking cache values are invalidated after a successful booking

## Technologies

Django, Django REST Framework, Simple JWT, drf-spectacular, SQLite, Redis, Celery, Requests, Loguru, Google OAuth/OIDC, Google Calendar API, SMTP, Pytest, Factory Boy, and GitHub Actions.

## Lessons Learned

The project demonstrates that service boundaries and domain constraints improve maintainability once API endpoints begin coordinating multiple systems. It also reveals the importance of cache-key consistency, database/backend environment parity, timezone normalization, exact overlap constraints, and real integration test coverage.

The gap between a working prototype and a production backend is visible: external API reliability, concurrency, observability, deployment configuration, and test depth must be as intentional as the core scheduling algorithm.

## Future Improvements

1. Fix and test the settings, calendar, and OAuth callback paths
2. Add PostgreSQL and environment-specific Redis configuration
3. Add weekly availability CRUD
4. Add cancellation and idempotency
5. Normalize timezone-aware booking intervals
6. Introduce overlap constraints and locking
7. Add API, OAuth, Celery, and concurrency tests
8. Add Docker and deployment automation
9. Add rate limiting, pagination, CORS, monitoring, and audit logging
10. Add a dependency manifest and license
