"""talk to google calendar api"""

from common import send_request
from hosts.models import GoogleCredentials
from bookings.models import WeeklyAvailability, DayOfWeek
from uuid import uuid4
from collections import defaultdict
from datetime import datetime
from loguru import logger
from django.core.cache import cache


class GoogleCalendarClient:

    CALENDAR_CREATE_URL = "https://www.googleapis.com/calendar/v3/calendars"
    CALENDARS_LIST_URL = "https://www.googleapis.com/calendar/v3/users/me/calendarList"
    BUSY_TIMES_LIST_URL = "https://www.googleapis.com/calendar/v3/freeBusy"
    EVENT_INSERT_URL = "https://www.googleapis.com/calendar/v3/calendars"

    def __init__(self, host):
        self.host = host

    def _get_valid_access_token(self):
        """get host access token to call google calendar api"""
        google_credential_instance = GoogleCredentials.objects.get(host=self.host)
        return google_credential_instance.get_valid_access_token()

    def create_google_calendar(self):
        """create google calendar specific to store meetings"""
        headers = {
            "Authorization": f"Bearer {self._get_valid_access_token()}",
            "Content-Type": "application/json",
        }
        json = {"summary": "MeetU"}
        res = send_request(
            method="POST", url=self.CALENDAR_CREATE_URL, json=json, headers=headers
        )
        calendar_id = res.get("id")
        return calendar_id

    # ----------------------------

    def _get_all_calendars_data(self):
        """call api to get all calendars"""
        cached = cache.get(
            f"{self.host.id}_calendars_data"
        )
        if cached:
            logger.info(f"got cached calendars_data ")
            return cached
        headers = {
            "Authorization": f"Bearer {self._get_valid_access_token()}",
            "Content-Type": "application/json",
        }
        calendars_data = send_request(
            method="GET",
            url=self.CALENDARS_LIST_URL,
            headers=headers,
            namespace="calendars",
        )
        cache.set(
            f"{self.host.id}_calendars_data",
            calendars_data,
            timeout=1800
        )
        return calendars_data

    def _get_busy_times(self, start_time, end_time, items, timezone="UTC"):
        """call freebust endpoint to get all busy times for all calendars"""
        cached = cache.get(
            f"{self.host.id}_busy_times"
        )
        if cached:
            logger.info(f"got cached busy_times ")

            return cached
        headers = {
            "Authorization": f"Bearer {self._get_valid_access_token()}",
            "Content-Type": "application/json",
        }
        data = {
            "timeMin": start_time.isoformat(),
            "timeMax": end_time.isoformat(),
            "items": [{"id": calendar_id} for calendar_id in items],
            "timeZone": timezone,
        }
        busy_times_data = send_request(
            method="POST",
            url=self.BUSY_TIMES_LIST_URL,
            headers=headers,
            json=data,
            namespace="busy_times",
        )
        logger.info(f"busy_times_data are {busy_times_data}")
        cache.set(
            f"{self.host.id}_busy_times",
            busy_times_data,
            timeout=600
        )
        return busy_times_data

    def create_event(self, calendar_id, start_datetime, end_datetime, title="MeetU event", timezone="UTC"):
        headers = {
            "Authorization": f"Bearer {self._get_valid_access_token()}",
            "Content-Type": "application/json",
        }
        data = {
            "summary": title,
            "start": {
                "dateTime": start_datetime.isoformat(),
                "timeZone": timezone,
            },
            "end": {
                "dateTime": end_datetime.isoformat(),
                "timeZone": timezone,
            },
            # disable auto reminder
            "reminders": {
                "useDefault": False,
                "overrides": []
            },
            # sync with  google meet 
            "conferenceData": {
                "createRequest": {
                    "requestId": str(uuid4()),
                    "conferenceSolutionKey": {"type": "hangoutsMeet"},
                }
            },
        }

        url = f"{self.EVENT_INSERT_URL}/{calendar_id}/events?conferenceDataVersion=1"
        event_data = send_request(
            method="POST", url=url, headers=headers, json=data, namespace="event_data"
        )
        return event_data

    