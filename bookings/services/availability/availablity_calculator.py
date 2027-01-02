from datetime import datetime, date, timedelta, time
from loguru import logger
from collections import defaultdict


class AvailabilityCalculator:
    MEETING_WINDOW = 7

    @classmethod
    def _group_times(cls, prased_times):
        grouped_times = {}
        for parsed_time in prased_times:
            start = parsed_time.get("start")
            end = parsed_time.get("end")
            start_date_time = datetime.fromisoformat(start)
            end_date_time = datetime.fromisoformat(end)
            day = start_date_time.strftime("%a").lower()
            date = start_date_time.strftime("%Y-%m-%d")
            start_time = start_date_time.time()
            end_time = end_date_time.time()
            if not date in grouped_times:
                grouped_times[date] = {}
                grouped_times[date]["day"] = day
                grouped_times[date]["periods"] = []

            grouped_times[date]["periods"].append([(start_time), (end_time)])
        logger.info(f"grouped_times are {grouped_times}")
        return grouped_times

    @classmethod
    def sort_times(cls, grouped_times):
        for grouped_time in grouped_times.values():
            grouped_time["periods"].sort(key=lambda period: period[0])
        logger.info(f"sorted_times are {grouped_times}")
        return grouped_times

    @classmethod
    def _merge_times(cls, sorted_times):
        for sorted_time in sorted_times.values():
            merged = []
            periods = sorted_time.get("periods", [])
            for period in periods:
                if not merged:
                    merged.append(period)
                else:
                    # check if merge
                    last_period = merged[-1]
                    if period[0] <= last_period[1]:
                        merged[-1][0] = last_period[0]
                        merged[-1][1] = max(last_period[1], period[1])
                    else:
                        merged.append(period)

            sorted_time["periods"] = merged
        logger.info(f"merged_times are {sorted_times}")
        return sorted_times

    @classmethod
    def _subtract_free_times(cls, free_periods, busy_periods):
        slots = []

        for free_period in free_periods:
            # fill it primarily with free time
            slots.append(free_period)

            # loop over busy_periods
            for busy_period in busy_periods:
                if not slots:
                    break
                # get variables
                free_time = slots[-1]
                start_free = free_time[0]
                end_free = free_time[1]
                start_busy = busy_period[0]
                end_busy = busy_period[1]
                # check if there is conflict
                # discard outside
                if start_busy <= start_free and end_busy <= start_free:
                    continue
                elif end_busy >= end_free and start_busy >= end_free:
                    continue

                # remove outside range from busy if found
                start_busy = max(start_busy, start_free)
                end_busy = min(end_busy, end_free)

                start = start_free, start_busy
                end = end_busy, end_free
                # remove old slot
                del slots[-1]
                # add only if it is between
                if not len(set(start)) == 1:
                    slots.append(start)

                if not len(set(end)) == 1:
                    slots.append(end)

        return slots

    @classmethod
    def _split_available_slots(cls, available_slot, meeting_duration):
        slots = []
        current_start = datetime.combine(date.today(), available_slot[0])
        end = datetime.combine(date.today(), available_slot[1])
        while (current_start + timedelta(minutes=meeting_duration)) <= end:
            slots.append(
                [
                    current_start.time(),
                    (current_start + timedelta(minutes=meeting_duration)).time(),
                ]
            )
            current_start = current_start + timedelta(minutes=meeting_duration)
        return slots

    @classmethod
    def _get_split_time_slots(cls, calculated_intervals, meeting_duration):
        final_intervals = []
        for calculated_interval in calculated_intervals:

            splitted_time_slots = cls._split_available_slots(
                calculated_interval, meeting_duration
            )

            final_intervals.extend(splitted_time_slots)
        logger.info(f"splitted calculated_intervals are {final_intervals}")
        return final_intervals

    @classmethod
    def _get_available_days(cls, meeting_window):

        today = date.today()
        c = 0
        available_days = []
        while c < meeting_window:
            available_days.append(today)
            today += timedelta(days=1)
            c += 1
        return available_days

    @classmethod
    def _get_today_passed_time(cls, reminder_period):
        start_date_time = datetime.combine(date.today(), time(0, 0, 0, 0))
        end_date_time = (
            datetime.now() + timedelta(minutes=reminder_period) + timedelta(minutes=10)
        )
        return {
            "start": start_date_time.isoformat(),
            "end": end_date_time.isoformat(),
        }

    @classmethod
    def _get_available_slots(
        cls,
        all_available_days,
        merged_weekly_available_intervals,
        merged_busy_times,
        meeting_duration,
    ):
        available_slot = defaultdict(dict)
        for available_day in all_available_days:
            day = available_day.strftime("%a").lower()
            date = available_day.strftime("%Y-%m-%d")
            # discard if not free time
            if not day in merged_weekly_available_intervals:
                continue
            free_times = merged_weekly_available_intervals[day]["periods"]
            day_busy_times = merged_busy_times.get(date)
            if not day_busy_times:
                splitted_slots = cls._get_split_time_slots(free_times, meeting_duration)
                available_slot[date]["periods"] = splitted_slots
                continue
            busy_times = day_busy_times.get("periods")
            # subtract
            calculated_intervals = cls._subtract_free_times(free_times, busy_times)
            # split
            splitted_slots = cls._get_split_time_slots(
                calculated_intervals, meeting_duration
            )
            available_slot[date]["periods"] = splitted_slots
        logger.info(f"available_slot are {dict(available_slot)}")
        return dict(available_slot)
