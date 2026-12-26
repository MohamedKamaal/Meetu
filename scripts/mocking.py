from bookings.services import GoogleCalendarClient
from hosts.models import Host
from bookings.models import WeeklyAvailability
from datetime import timedelta
from django.utils import timezone
from collections import defaultdict


def run():
    def _merge_sorted_busy_times(sorted_busy_times):
        for sorted_busy_time in sorted_busy_times.values():
            merged = []
            periods = sorted_busy_time.get("periods", [])
            for period in periods:
                if not merged:
                    merged.append(period)
                else:
                    # check if merge
                    last_period = merged[-1]
                    if period[0] <= last_period[1]:
                        merged[-1][0] = last_period[0]
                        merged[-1][1] = period[1]
                    else:
                        merged.append(period)

            sorted_busy_time["periods"] = merged
        return sorted_busy_times

    host = Host.objects.first()

    available_periods = WeeklyAvailability.objects.filter(
        booking_config__host=host
    ).order_by("day", "start_time")
    # print(available_periods)
    weekly_available = defaultdict(dict)
    for available_period in available_periods:
        day = available_period.day
        start_time = available_period.start_time
        end_time = available_period.end_time
        periods = weekly_available.get("periods")
        if not periods:
            weekly_available[day]["periods"] = []
        weekly_available[day]["periods"].append([start_time, end_time])

    print(dict(weekly_available))
    merged = _merge_sorted_busy_times(weekly_available)
    print(merged)
