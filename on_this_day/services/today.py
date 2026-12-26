from datetime import datetime
from common import send_request
import random


class TodayEvent:
    base_url = "https://byabbe.se/on-this-day/{month}/{day}/events.json"

    def get_today_event(self):

        today = datetime.now()
        month = today.month
        day = today.day
        url = self.base_url.format(month=month, day=day)
        events_data = send_request(url=url, method="get")
        events = events_data.get("events", [])
        if events:
            event = random.choice(events)
            return event
