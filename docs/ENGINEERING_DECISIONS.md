# Engineering Decisions and Code Examples

## Separation of Concerns

The booking view delegates validation and interval logic to serializers/services:

- [`BookingCreateAPIView`](../bookings/views/booking.py) resolves the host and invokes `BookingService`.
- [`BookingService`](../bookings/services/booking/booking.py) validates availability and creates database state.
- [`GoogleCalendarClient`](../bookings/services/google/client.py) owns Google HTTP calls.
- [`AvailabilityCalculator`](../bookings/services/availability/availablity_calculator.py) owns interval operations.

This is a clear improvement over putting every operation in a view.

## Service Layer

`AvailabilityService` is an orchestrator that combines calendar APIs, cached data, weekly availability, and interval calculation. `BookingService` centralizes booking validation and follow-up tasks. It demonstrates that the project has moved beyond thin CRUD-only views.

The service layer is not fully Clean Architecture because services import concrete Django models and concrete HTTP libraries directly. Interfaces and protocol boundaries could improve testability.

## SOLID Principles

Positive examples:

- **Single responsibility:** `GoogleCalendarParser` transforms API data, while `GoogleCalendarClient` performs HTTP operations.
- **Open/closed:** text and HTML template names are selected inside task functions, but adding new recipient types would require branching.
- **Interface segregation:** no large repository interface is used, so services depend only on Django/query structures they need.
- **Dependency inversion:** not strongly demonstrated; `AvailabilityService` instantiates concrete `GoogleCalendarClient`, `WeeklyAvailable`, and `AvailabilityCalculator` classes.

## DRY

Positive examples include shared `send_request`, `send_mail`, cache helpers, and Celery task exports. The model/serializer/factory split also avoids manually duplicating schema fixtures.

Repeated cache-key strings and repeated host lookup/query code are opportunities for cleanup.

## Transactions

The OAuth callback uses `transaction.atomic()` when creating/updating host and credential records:

```python
with transaction.atomic():
    host, created = self._create_or_update_host(...)
    google_credential_instance, _ = (
        self._create_or_update_google_credenials(...)
    )
```

Booking creation also uses an atomic block and `select_for_update()` on the host row:

```python
with transaction.atomic():
    host = Host.objects.select_for_update().get(id=self.host.id)
    # validate and create
```

This is useful for enforcing host-locked booking checks. It must be paired with an overlap constraint or advisory lock for production concurrency.

## Caching

The code caches:

- OAuth PKCE state verifiers
- Calendar lists
- FreeBusy results
- Weekly availability
- Final availability slots

Debug mode uses locmem; non-debug mode uses Redis. Cache invalidation is present after booking creation.

The implementation does not consistently use `common.CacheKeys`, so the invalidation keys differ from keys written in several services. This is a correctness risk.

## Background Jobs

Celery handles Google event creation, confirmation emails, reminder emails, and a calendar-creation task. Booking follow-up work is scheduled after commit. In debug mode tasks execute eagerly.

`create_google_calendar` is not currently called by the OAuth callback. The calendar task also passes a credential ID instead of a host and instantiates the Google client with the wrong argument.

## Error Handling

Custom DRF exceptions cover already-booked and unavailable bookings, OAuth state, missing ID tokens, and credential refresh failures. HTTP requests propagate `requests.RequestException`. Missing bookings in email/event tasks return cleanly.

Gaps include generic `ValueError` errors for OAuth claims, no structured Celery failure logging, no retries for some operations, and no centralized exception-to-API mapping.

## Logging

Loguru is configured to write INFO logs to `logs/app.log`, rotating at 10 MB and retaining 30 days. The HTTP wrapper, availability calculator, and cache operations log useful state.

Some logs can expose token payloads or external API response data, including the Google token exchange response. This must be removed before production.

## Testing Strategy

The present suite has:

- Model cascade/uniqueness tests
- Booking slug and booking URL tests
- Serializer validator tests
- One external On This Day mocked API test

The tests use pytest-django and Factory Boy.

Missing:

- End-to-end booking API tests
- OAuth tests
- Google Calendar client tests
- Availability integration tests
- Celery task tests
- Concurrency tests
- Authentication/permission tests
- Real assertions in serializer tests

Several files under `tests/services/` use names not matching the pytest test pattern and may not collect. The suite currently reports 20 passing tests, but the result can overstate actual coverage.
