from bookings.models import BookingConfig, WeeklyAvailability
from hosts.models import Host
from collections import defaultdict


def run():
    host = Host.objects.first()
    booking_config = BookingConfig.objects.first()
    available_times = (
        WeeklyAvailability.objects.select_related("booking_config")
        .filter(booking_config__host=host)
        .order_by("day", "start_time")
    )

    free_times = defaultdict(list)
    for interval in available_times:
        print(interval)
        free_times[interval.day].append(
            (interval.start_time.strftime("%H:%M"), interval.end_time.strftime("%H:%M"))
        )
    print(dict(free_times))
