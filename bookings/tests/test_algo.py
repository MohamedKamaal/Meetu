# from unittest.mock import patch
# from bookings.services import GoogleCalendarClient
# from loguru import logger
# from bookings.tests.mockups import (
#     busy_times_data,
#     calendars,
#     fake_weekly,
#     meeting_duration,
# )


# def test_get_busy_time():
#     with (
#         patch(
#             "bookings.services.google_calendar_client.GoogleCalendarClient._get_all_calendars_data"
#         ) as fake_calendars_data,
#         patch(
#             "bookings.services.google_calendar_client.GoogleCalendarClient._get_busy_times"
#         ) as fake_busy_times_data,
#         patch(
#             "bookings.services.google_calendar_client.GoogleCalendarClient._get_week_availability"
#         ) as fake_week_availability,
#     ):

#         fake_calendars_data.return_value = calendars
#         fake_busy_times_data.return_value = busy_times_data
#         fake_week_availability.return_value = fake_weekly
#         service = GoogleCalendarClient(
#             google_credentials_id="test_google_credentials_id",
#             meeting_duration=meeting_duration,
#         )
#         splitted_slots = service.get_busy_times(
#             "fake_start_time",
#             "fake_end_time",
#         )
#         logger.info(f"splitted_slots are {splitted_slots}")
#         assert splitted_slots is not None
