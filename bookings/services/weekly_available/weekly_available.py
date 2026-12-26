from bookings.models import WeeklyAvailability

from loguru import logger
from django.core.cache import cache 

class WeeklyAvailable:

    def __init__(self, host):
        self.host = host

    def _get_week_availability(self):
        cached = cache.get(
            f"{self.host.id}_weekly_available_periods"
        )
        if cached:
            logger.info(f"got cached weekly_available_periods ")

            return cached
        weekly_available_periods = WeeklyAvailability.objects.filter(
            booking_config__host=self.host
        ).order_by("day", "start_time")
        logger.info(f"weekly_available_periods are {weekly_available_periods}")
        cache.set(
            f"{self.host.id}_weekly_available_periods",
            weekly_available_periods,
            timeout=1800
        )
        return weekly_available_periods
