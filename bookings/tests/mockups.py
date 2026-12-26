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


busy_times_data = {
    "kind": "calendar#freeBusy",
    "timeMin": "2026-12-23T03:48:05.042Z",
    "timeMax": "2026-12-29T03:48:05.042Z",
    "calendars": {
        "mohamedkamal.analytics@gmail.com": {
            "busy": [{"start": "2026-12-23T08:15:00Z", "end": "2026-12-23T11:30:00Z"}]
        },
        "en.eg#holiday@group.v.calendar.google.com": {
            "errors": [{"domain": "global", "reason": "notFound"}],
            "busy": [],
        },
        "c922b90f85d3ad483eb75927ce4e8764a04688d1735ea1d169003a91cf7e34d2@group.calendar.google.com": {
            "busy": [
                {"start": "2026-12-23T04:30:00Z", "end": "2026-12-23T11:15:00Z"},
                {"start": "2026-12-23T16:45:00Z", "end": "2026-12-23T21:30:00Z"},
            ]
        },
    },
}

import datetime

final_busy_data = {
    "2026-12-23": {
        "day": "wed",
        "periods": [
            [
                datetime.datetime(2026, 12, 23, 4, 30, tzinfo=datetime.timezone.utc),
                datetime.datetime(2026, 12, 23, 11, 30, tzinfo=datetime.timezone.utc),
            ],
            [
                datetime.datetime(2026, 12, 23, 16, 45, tzinfo=datetime.timezone.utc),
                datetime.datetime(2026, 12, 23, 21, 30, tzinfo=datetime.timezone.utc),
            ],
        ],
    }
}

from datetime import time, timedelta
from bookings.models import WeeklyAvailability

fake_weekly = [
    # saturday -> merge into 09:00 - 17:00
    WeeklyAvailability(
        day="sat",
        start_time=time(9, 0),
        end_time=time(12, 0),
    ),
    WeeklyAvailability(
        day="sat",
        start_time=time(12, 0),
        end_time=time(17, 0),
    ),
    # Tuesday -> merge into 08:30 - 16:00
    WeeklyAvailability(
        day="tue",
        start_time=time(8, 30),
        end_time=time(11, 30),
    ),
    WeeklyAvailability(
        day="tue",
        start_time=time(11, 00),
        end_time=time(16, 0),
    ),
    # Wednesday -> stay separate
    WeeklyAvailability(
        day="wed",
        start_time=time(9, 0),
        end_time=time(11, 0),
    ),
    WeeklyAvailability(
        day="wed",
        start_time=time(13, 0),
        end_time=time(17, 0),
    ),
    # Thursday -> merge into 10:00 - 18:00
    WeeklyAvailability(
        day="thu",
        start_time=time(10, 0),
        end_time=time(14, 0),
    ),
    WeeklyAvailability(
        day="thu",
        start_time=time(12, 0),
        end_time=time(18, 0),
    ),
    # Friday -> stay separate
    WeeklyAvailability(
        day="fri",
        start_time=time(9, 0),
        end_time=time(12, 0),
    ),
    WeeklyAvailability(
        day="fri",
        start_time=time(14, 0),
        end_time=time(18, 0),
    ),
]


meeting_duration = timedelta(minutes=30)
