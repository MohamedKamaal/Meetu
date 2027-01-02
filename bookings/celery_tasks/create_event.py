from bookings.services import GoogleCalendarClient, GoogleCalendarParser
from celery import shared_task
from hosts.models import Host
from bookings.models import Booking


@shared_task(autoretry_for=(Exception,), max_retries=3)
def create_booking_event(booking_id):
    try:
        booking = Booking.objects.select_related("host__booking_config").get(
            id=booking_id
        )
    except Booking.DoesNotExist:
        return

    service = GoogleCalendarClient(booking.host)
    event_data = service.create_event(
        booking.host.booking_config.calendar_id,
        booking.start_datetime,
        booking.end_datetime,
    )
    parsed_event_data = GoogleCalendarParser._parse_event_created(event_data)
    google_event_id = parsed_event_data["event_id"]
    google_meeting_url = parsed_event_data["meeting_url"]
    booking.google_event_id = google_event_id
    booking.google_meeting_url = google_meeting_url

    booking.save(update_fields=["google_event_id", "google_meeting_url"])
