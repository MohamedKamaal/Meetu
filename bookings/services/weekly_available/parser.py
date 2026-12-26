from collections import defaultdict
from loguru import logger


class WeeklyAvailableParser:

    @classmethod
    def _parse_week_availability(cls, weekly_available_periods):
        """parse week availability"""
        parsed_weekly_available_periods = defaultdict(dict)
        for weekly_available_period in weekly_available_periods:
            day = weekly_available_period.day
            start_time = weekly_available_period.start_time
            end_time = weekly_available_period.end_time
            periods = parsed_weekly_available_periods[day].get("periods")
            if not periods:
                parsed_weekly_available_periods[day]["periods"] = []
            parsed_weekly_available_periods[day]["periods"].append(
                [start_time, end_time]
            )
        logger.info(
            f"parsed_weekly_available_periods are {dict(parsed_weekly_available_periods)}"
        )
        return dict(parsed_weekly_available_periods)
