import pytest
from bookings.tests.factories import BookingConfigFactory
from bookings.serializers import HostBookingConfigSerializer
from rest_framework.exceptions import ValidationError


def is_valid(data):
    booking_config = BookingConfigFactory()
    incoming_data = {str(data): data}
    serializer = HostBookingConfigSerializer(
        instance=booking_config, data=data, partial=True
    )
    return serializer.is_valid()


@pytest.mark.django_db
@pytest.mark.parametrize(
    "booking_duration_minutes,result", [(-1, False), (0, False), (10, True)]
)
def test_validation_booking_duration_minutes(booking_duration_minutes, result):
    return is_valid(booking_duration_minutes)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "reminder_minutes,result", [(-1, False), (0, False), (10, True)]
)
def test_validation_reminder_minutes(reminder_minutes, result):
    return is_valid(reminder_minutes)


@pytest.mark.django_db
@pytest.mark.parametrize("buffer_minutes,result", [(-1, False), (0, False), (10, True)])
def test_validation_buffer_minutes(buffer_minutes, result):
    return is_valid(buffer_minutes)


@pytest.mark.django_db
@pytest.mark.parametrize("timezone,result", [("not_timezone", False), ("UTC", False)])
def test_validation_timezone(timezone, result):
    return is_valid(timezone)
