# Architecture

## Architectural Style

MeetU is a modular Django monolith. It has three Django apps and a small shared utility package:

- `hosts`: identity and external OAuth credentials
- `bookings`: scheduling and Google Calendar operations
- `on_this_day`: isolated external-events experiment

The application is not a microservice system and is not fully Clean Architecture. It uses a practical Django-oriented service layer around views, serializers, ORM models, external clients, caching, and Celery.

## High-Level Architecture

```mermaid
flowchart LR
    Client[Web or API Client] --> DRF[Django REST Framework Views]
    DRF --> Serializers[DRF Serializers]
    DRF --> Services[Application Services]
    Services --> ORM[Django ORM]
    ORM --> SQLite[(SQLite)]
    Services --> Google[Google OAuth / Calendar APIs]
    Services --> Cache[(LocMem or Redis Cache)]
    Services --> Tasks[Celery Tasks]
    Tasks --> Redis[(Redis Broker/Backend)]
    Tasks --> Email[SMTP Email]
    Tasks --> Google
```

## Django Apps

### `hosts`

- Custom `Host` model and custom user manager
- `GoogleCredentials` one-to-one model
- OAuth authorization URL and callback handling
- Google ID-token verification
- Simple JWT issuance
- Host creation signal that creates `BookingConfig`

### `bookings`

- `Booking`, `BookingConfig`, `WeeklyAvailability`, and `DayOfWeek`
- Public availability and booking endpoints
- Authenticated host configuration and booking endpoints
- Availability, calendar, weekly-availability, and booking services
- Celery tasks for calendar events and email
- HTML and text email templates

### `on_this_day`

- `TodayEvent` calls `https://byabbe.se/on-this-day`
- Randomly selects an event
- Has no model-backed API and no URL configuration

### `common`

- Shared `requests` wrapper
- Shared Django email renderer/sender
- Cache-key helper names

## Service Layer

The main orchestration services are:

- `AvailabilityService`: coordinates calendars, busy periods, weekly availability, and slot calculation
- `BookingService`: validates and creates a booking, then dispatches post-commit work
- `GoogleCalendarClient`: talks to Google Calendar endpoints
- `GoogleCalendarParser`: transforms Google API payloads
- `WeeklyAvailable` and `WeeklyAvailableParser`: load and transform host availability
- `AvailabilityCalculator`: merges intervals and subtracts busy periods
- `GoogleOauthService`: owns Google OAuth state, PKCE, token exchange, and credential update

## Domain and Infrastructure Logic

Models implement persistence and a small amount of domain state, including `GoogleCredentials.is_access_token_active`. Views are thin HTTP adapters. The booking and availability services contain orchestration/domain logic. Google, email, Redis, and SMTP are infrastructure adapters.

The architecture is partially separated but not fully inverted: services instantiate concrete Django ORM models and concrete HTTP clients rather than accepting interfaces. This is a useful precursor to Clean Architecture, but not complete dependency inversion.

## External APIs

- Google OAuth/OIDC authorization and token endpoints
- Google UserInfo/OIDC ID-token verification
- Google Calendar calendar-list endpoint
- Google Calendar FreeBusy endpoint
- Google Calendar event insertion endpoint
- Byabbe “On This Day” API (unused by application routing)
- SMTP provider

## Data Flow

HTTP request → URL configuration → DRF view → serializer or service → Django ORM/cache/HTTP API → response.

Booking follow-up work is triggered after a database transaction commits:

1. Create booking event task
2. Send client and host confirmation emails
3. Schedule client and host reminder tasks

## Authentication Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as MeetU API
    participant Cache
    participant Google
    participant DB as SQLite

    C->>API: GET /google/auth
    API->>Cache: Store state -> PKCE verifier
    API-->>C: Google authorization URL
    C->>Google: Sign in and authorize
    Google-->>C: Redirect with code/state
    C->>API: GET /google/callback?state&code
    API->>Cache: Read and delete PKCE verifier
    API->>Google: Exchange code for tokens
    Google-->>API: ID, access, refresh tokens
    API->>API: Verify ID token and email
    API->>DB: Create/update Host and credentials
    API-->>C: Simple JWT access/refresh tokens
```

## Booking Flow

```mermaid
sequenceDiagram
    participant C as Client
    participant API as DRF Booking View
    participant BS as BookingService
    participant AS as AvailabilityService
    participant DB as Django ORM
    participant Celery

    C->>API: GET /hosts/{slug}/
    API->>AS: Get available slots
    AS-->>API: Available intervals
    API-->>C: available_slots

    C->>API: POST /hosts/{slug}/book/
    API->>BS: Create booking with validated data
    BS->>AS: Recompute availability
    BS->>DB: Lock host and validate interval
    DB-->>BS: Booking record
    BS->>DB: Commit transaction
    BS-->>Celery: Enqueue event and email tasks
    BS-->>Celery: Schedule reminders by ETA
    API-->>C: 201 success message
```

## Availability Calculation Flow

```mermaid
flowchart TD
    A[AvailabilityService] --> B[Get calendar list]
    B --> C[Extract calendar IDs]
    C --> D[Query Google FreeBusy]
    D --> E[Parse busy intervals]
    E --> F[Add passed-time reminder interval]
    F --> G[Group busy times by date]
    G --> H[Sort and merge intervals]
    H --> I[Load host weekly availability]
    I --> J[Parse and merge free intervals]
    J --> K[Generate meeting window days]
    K --> L[Subtract busy periods per weekday]
    L --> M[Split remaining periods by duration]
    M --> N[Cache and return slots]
```

Important implementation behavior:

- `MEETING_WINDOW` is seven days.
- The window begins at `timezone.now()` plus configured reminder and buffer minutes.
- `date.today()` and `datetime.now()` are used for slot splitting/current time.
- Weekly intervals are stored in the host timezone, while slot calculation uses naive `time` objects in several places.
- The configuration has a buffer field, but the availability window currently applies it only before the start of the window rather than spacing every slot.
- Reminder and passed-time handling is merged into busy periods.

## Celery Workflow

```mermaid
flowchart TD
    B[Booking committed] --> E[create_booking_event.delay]
    B --> C1[send_confirmation_email client]
    B --> C2[send_confirmation_email host]
    B --> R1[Reminder ETA client]
    B --> R2[Reminder ETA host]
    E --> EB[Google event insert]
    EB --> U[Update Booking with event ID and Meet URL]
    C1 --> EM1[Django Email]
    C2 --> EM2[Django Email]
    R1 --> EM3[Django reminder]
    R2 --> EM4[Django reminder]
```

Celery tasks use eager execution for `DEBUG=true`. In non-debug mode, the project points at Redis broker database `0` and result backend database `1`.
