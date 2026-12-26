"""orchestrator service"""


from bookings.services.google import (
    GoogleCalendarClient,
    GoogleCalendarParser
)
from bookings.services.weekly_available import (
    WeeklyAvailable,
    WeeklyAvailableParser,
)
from bookings.services.availability.availablity_calculator import (
    AvailabilityCalculator
)

from loguru import logger
from django.conf import settings
from datetime import timedelta 
from django.utils import timezone
from django.core.cache import cache 

class AvailabilityService:
    MEETING_WINDOW = settings.MEETING_WINDOW
    def __init__(self, host):
        self.host = host
        self.calendar_client = GoogleCalendarClient(host)
        self.calendar_parser = GoogleCalendarParser
        self.weekly_available_service = WeeklyAvailable(host)
        self.weekly_available_parser = WeeklyAvailableParser
        self.availability_calculator = AvailabilityCalculator

    def get_available_slots(self):
        """
        orchestration function
        1- get or call calendars ids endpoint
        2- parse to get caleders ids
        3- get or call free busy endpoint
        4- parse to aggregate per day
        5- get weekly availbe intervals
        6- subtract
        7- split 
        """
        cache_key = f"{self.host.id}_available_slots"
        cached = cache.get(
            cache_key
        )
        if cached:
            return cached
        start_time = timezone.now() + timedelta(minutes = self.host.booking_config.reminder_minutes) + timedelta(minutes=self.host.booking_config.buffer_minutes)
        end_time = start_time + timedelta(days=self.MEETING_WINDOW)
        
        # get calendars ids
        calendars_data = self.calendar_client._get_all_calendars_data()
        calendars_ids = self.calendar_parser._parse_calendars_data(calendars_data)

        # get busy intervals
        busy_times_data = self.calendar_client._get_busy_times(
            start_time, end_time, calendars_ids,self.host.booking_config.timezone 
        )
        today_passed_time = self.availability_calculator._get_today_passed_time(
            self.host.booking_config.reminder_minutes
        )
        prased_busy_times = self.calendar_parser._parse_busy_times(busy_times_data)
        prased_busy_times.append(today_passed_time)
        grouped_busy_times = self.availability_calculator._group_times(
            prased_busy_times
        )
        sorted_busy_times = self.availability_calculator.sort_times(grouped_busy_times)
        merged_busy_times = self.availability_calculator._merge_times(sorted_busy_times)

        # get weekly available
        weekly_available_intervals = (
            self.weekly_available_service._get_week_availability()
        )
        parsed_weekly_available_intervals = (
            self.weekly_available_parser._parse_week_availability(
                weekly_available_intervals
            )
        )
        # merge
        merged_weekly_available_intervals = self.availability_calculator._merge_times(
            parsed_weekly_available_intervals
        )
        # whole window
        all_available_days = self.availability_calculator._get_available_days(self.MEETING_WINDOW)
        available_slots = self.availability_calculator._get_available_slots(
            all_available_days,
            merged_weekly_available_intervals,
            merged_busy_times,
            self.host.booking_config.booking_duration_minutes,
        )
        cached = cache.set(
            cache_key,
            available_slots,
            timeout=300
        )
        logger.info(f"available_slots are {available_slots}")
        return available_slots
