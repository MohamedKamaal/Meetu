from loguru import logger

""" parser """


class GoogleCalendarParser:

    @classmethod
    def _parse_calendars_data(cls, calendars_data):
        """get all host calendars ids"""
        calendars = calendars_data.get("items", [])
        calendars_ids = [calendar.get("id") for calendar in calendars]
        return calendars_ids

    @classmethod
    def _parse_busy_times(cls, busy_times_data):
        """parse busy times"""
        prased_busy_times = []
        calendars = busy_times_data.get("calendars", [])
        if calendars:
            for calendar_id in calendars.keys():
                calendar = calendars[calendar_id]
                busy_times = calendar.get("busy", [])
                if busy_times:
                    prased_busy_times.extend(busy_times)
        logger.info(f"prased_busy_times are {prased_busy_times}")
        return prased_busy_times

    @classmethod
    def _parse_event_created(cls, event_data):
        event_id = event_data.get("id")
        conference = event_data.get("conferenceData", {}) or {}
        meeting_id = conference.get("conferenceId")

        meeting_url = None
        for ep in conference.get("entryPoints", []):
            if ep.get("entryPointType") == "video":
                meeting_url = ep.get("uri")
                break

        return {
            "event_id": event_id,
            "meeting_url": meeting_url,
        }
