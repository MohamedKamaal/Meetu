# API Documentation Review

Base URL examples use `/` as configured by Django.

## Implemented Endpoint Table

| Endpoint | Method | Authentication | Request | Response | Purpose |
|---|---|---|---|---|---|
| `/google/auth` | `GET` | No | None | `{"auth_url": "<url>"}` | Generate Google OAuth/PKCE authorization URL |
| `/google/callback` | `GET` | No | Query: `state` required, `code` required unless Google returns `error`; `error` optional | `{"refresh_token": "...", "access_token": "..."}` | Exchange callback code, verify identity, create/update host, issue JWTs |
| `/refresh-token/` | `POST` | No; refresh token in body | Simple JWT refresh payload | Simple JWT library response, normally `access` and optionally `refresh` | Refresh access token |
| `/logout/` | `POST` | Refresh token payload | Simple JWT blacklist payload | Simple JWT library response | Add refresh token to blacklist |
| `/hosts/{booking_slug}/` | `GET` | No | Path UUID slug | `{"available_slots": {"YYYY-MM-DD": {"periods": [[...], ...]}}}` | Return available meeting intervals |
| `/hosts/{booking_slug}/book/` | `POST` | No | `client_username`, `client_email`, `start_datetime`, `end_datetime` | `201 "booking cretead successfully"` | Create a public booking |
| `/hosts/settings/` | `GET` | JWT | None | `timezone`, `booking_duration_minutes`, `reminder_minutes`, `buffer_minutes` | Retrieve host booking settings |
| `/hosts/settings/` | `PATCH` | JWT | Partial settings object | Submitted/serialized booking configuration | Update host booking settings |
| `/hosts/bookings/` | `GET` | JWT | Optional Django filter parameters; `status`, `client_email`, `search`, ordering | Booking list | List bookings belonging to the current host |
| `/hosts/bookings/{id}/` | `GET` | JWT | Path integer booking ID | Booking detail | Retrieve one booking belonging to the current host |
| `/admin/` | Browser | Django admin authentication | Django admin request | Django admin UI | Administrative management |
| `/api/schema/` | `GET` | No by DRF default | None | OpenAPI 3 schema | Machine-readable schema |
| `/api/docs/` | `GET` | No | None | Swagger UI | Interactive API documentation |
| `/api/redoc/` | `GET` | No | None | ReDoc UI | Alternative API documentation |

## Booking Resource Shape

Read serializer fields:

```json
{
  "id": "uuid",
  "client_username": "string",
  "client_email": "string",
  "start_datetime": "ISO-8601 datetime",
  "end_datetime": "ISO-8601 datetime",
  "status": "c | ca | co",
  "created_at": "ISO-8601 datetime"
}
```

Create serializer fields:

```json
{
  "client_username": "string",
  "client_email": "string",
  "start_datetime": "ISO-8601 datetime",
  "end_datetime": "ISO-8601 datetime"
}
```

## Query and Filter Behavior

The host booking list supports:

- Filters: `status`, `client_email`
- Search: `client_username`, `client_email`
- Ordering fields: `start_datetime`, `end_datetime`

DRF ordering method defaults and SearchFilter configuration exist, but `SearchFilter` is imported in the view and not enabled in `filter_backends`; DjangoFilterBackend alone is enabled.

## Missing Validation and Inconsistent Naming

### Critical

1. **Settings PATCH uses the wrong instance.** `HostBookingConfigRetrieveUpdateAPIView.patch()` passes `request.user` to `get_serializer(instance=...)`, where the serializer expects `BookingConfig`. This view is likely to fail or reject updates incorrectly.
2. **Booking create does not validate interval duration.** The create serializer only validates fields required by `ModelSerializer`; the service compares exact returned periods, but does not enforce that `end_datetime - start_datetime == booking_duration_minutes`.
3. **Booking create is vulnerable to timezone edge cases.** It compares naive `.time()` values from aware datetimes against naive availability times and does not normalize timezone explicitly.
4. **Race condition protection is incomplete.** It locks the host but does not enforce overlap constraints; the unique constraint only protects exact identical start/end intervals.
5. **Callback OAuth exception handling is inconsistent.** OAuth, token, and identity errors are not consistently translated into stable API error bodies.

### Validation

- `client_username` and `client_email` have model limits but no explicit input rules beyond DRF defaults.
- Booking create does not validate that `start_datetime < end_datetime`.
- Booking create does not reject already cancelled/completed records, although the exact interval uniqueness applies regardless of status.
- Booking status is exposed in read-only serializer fields but the create serializer does not permit status updates.
- Settings allow no maximum limits for duration, reminder, or buffer values.
- Buffer/reminder validation rejects zero and negatives but allows implausibly large values.
- Timezone validation uses `zoneinfo.available_timezones()` but tests for `"UTC"` return a result inconsistent with the test helper.

### Naming and Response

- `HostBookingConfigRetrieveUpdateAPIView` is long and mixes host/config naming.
- `BookingReadSerializer` is used as `serializer` instead of `serializer_class` in the retrieve view, so generic retrieve behavior may be incorrect.
- Booking creation returns a misspelled plain string: `"booking cretead successfully"` rather than structured JSON.
- Route names contain hyphens/case inconsistencies such as `booking-available_slots-list` and `BookingConfig-retrieve-update`.
- `_create_or_update_google_credenials` has a misspelling.
- `_get_split_time_slots`, `prased_busy_times`, and `_group_times` contain naming typos.
- Several private methods use `_` despite containing public orchestration behavior.
- The API returns a 400 custom exception for an unavailable interval, which could be a 409 conflict in a more REST-oriented design.

## Missing API Capabilities

No implemented endpoint exists for:

- Creating/updating/deleting weekly availability intervals
- Cancellation or deletion of bookings
- Host profile retrieval or password login
- Google credential revocation
- Calendar selection or dedicated calendar creation callback
- Celery task status
- Pagination
- Public booking detail retrieval
