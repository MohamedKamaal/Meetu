from celery import shared_task
from bookings.services import GoogleCalendarClient
from bookings.models import BookingConfig
from hosts.models import Host


@shared_task
def create_google_calendar(host_id, google_credentials_id):
    """Create Google Calendar and save it in host BookingConfig."""
    host = Host.objects.get(id=host_id)
    service = GoogleCalendarClient(google_credentials_id)
    calendar_id = service.create_google_calendar()
    if not hasattr(host, "booking_config"):
        BookingConfig.objects.create(host=host, calendar_id=calendar_id)
    else:
        BookingConfig = host.booking_config
        BookingConfig.calendar_id = calendar_id
        BookingConfig.save(update_fields=["calendar_id"])
