from bookings.services import GoogleCalendarClient
from hosts.models import GoogleCredentials
from datetime import timedelta
from django.utils import timezone


def run():
    google_creds = GoogleCredentials.objects.last()
    host = google_creds.host
    booking_config = host.booking_config
    booking_calendar_id = booking_config.calendar_id

    service = GoogleCalendarClient(google_creds.id)
    calendars = {
        "kind": "calendar#calendarList",
        "etag": '"p33npjht8kjapg0o"',
        "nextSyncToken": "CO-Zx6ik1ZgDEiBtb2hhbWVka2FtYWwuYW5hbHl0aWNzQGdtYWlsLmNvbQ==",
        "items": [
            {
                "kind": "calendar#calendarListEntry",
                "etag": '"1797308719307679"',
                "id": "mohamedkamal.analytics@gmail.com",
                "summary": "mohamedkamal.analytics@gmail.com",
                "timeZone": "UTC",
                "colorId": "14",
                "backgroundColor": "#9fe1e7",
                "foregroundColor": "#000000",
                "accessRole": "owner",
                "defaultReminders": [{"method": "popup", "minutes": 30}],
                "notificationSettings": {
                    "notifications": [
                        {"type": "eventCreation", "method": "email"},
                        {"type": "eventChange", "method": "email"},
                        {"type": "eventCancellation", "method": "email"},
                        {"type": "eventResponse", "method": "email"},
                    ]
                },
                "primary": True,
                "conferenceProperties": {
                    "allowedConferenceSolutionTypes": ["hangoutsMeet"]
                },
            },
            {
                "kind": "calendar#calendarListEntry",
                "etag": '"1797308727512495"',
                "id": "en.eg#holiday@group.v.calendar.google.com",
                "summary": "Holidays in Egypt",
                "description": "Holidays and Observances in Egypt",
                "timeZone": "UTC",
                "colorId": "8",
                "backgroundColor": "#16a765",
                "foregroundColor": "#000000",
                "selected": True,
                "accessRole": "reader",
                "defaultReminders": [],
                "conferenceProperties": {
                    "allowedConferenceSolutionTypes": ["hangoutsMeet"]
                },
            },
            {
                "kind": "calendar#calendarListEntry",
                "etag": '"1797308773987551"',
                "id": "c922b90f85d3ad483eb75927ce4e8764a04688d1735ea1d169003a91cf7e34d2@group.calendar.google.com",
                "summary": "MeetU",
                "timeZone": "UTC",
                "dataOwner": "mohamedkamal.analytics@gmail.com",
                "colorId": "17",
                "backgroundColor": "#9a9cff",
                "foregroundColor": "#000000",
                "selected": True,
                "accessRole": "owner",
                "defaultReminders": [],
                "conferenceProperties": {
                    "allowedConferenceSolutionTypes": ["hangoutsMeet"]
                },
            },
        ],
    }
    calendars_data = calendars.get("items", [])
    calendars_ids = service._parse_calendars_data(calendars_data)
    print(calendars_ids)

    # get busy times
    start_time = timezone.now()
    end_time = start_time + timedelta(days=10)
    items = calendars_ids
    busy_times = service._get_busy_times(start_time, end_time, items)
    # print(busy_times)
    agg_busy_times = service._parse_busy_times(busy_times)
    print(agg_busy_times)
