import pytest
from unittest.mock import Mock, MagicMock, patch
from on_this_day.services import TodayEvent
from loguru import logger
from on_this_day.tests.mockups import today_events


def test_call_api():
    with patch("on_this_day.services.today.send_request") as fake_request:
        fake_request.return_value = today_events
        event = TodayEvent().get_today_event()
        logger.info(event)
        assert event is not None
        assert type(event) == dict
        assert event in today_events["events"]
