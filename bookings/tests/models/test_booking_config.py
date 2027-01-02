import pytest
from bookings.models import BookingConfig, WeeklyAvailability
from hosts.tests.factories import HostFactory, HostWithoutSignalFactory
from bookings.tests.factories import BookingConfigFactory, WeeklyAvailabilityFactory
from django.db import IntegrityError
from uuid import uuid4
from datetime import time
from unittest.mock import patch


@pytest.mark.django_db
# ensure when host is deleted then booking config is deleted
def test_booking_config_host_cascade():
    host = HostFactory()
    host_id = host.id

    host.delete()

    assert not BookingConfig.objects.filter(host_id=host_id).exists()


# ensure booking slug is unique
@pytest.mark.django_db
def test_booking_config_unique_booking_slug():
    host_1 = HostWithoutSignalFactory()
    host_2 = HostWithoutSignalFactory()
    slug = uuid4()

    BookingConfigFactory(host=host_1, booking_slug=slug)
    with pytest.raises(IntegrityError):
        BookingConfigFactory(host=host_2, booking_slug=slug)


# ensure booking url
@pytest.mark.parametrize(
    "fake_frontend_url",
    [
        ("https://fake.com/"),
        ("https://fake.com"),
    ],
)
@pytest.mark.django_db
def test_booking_url(fake_frontend_url):
    booking_config = BookingConfigFactory()
    booking_slug = booking_config.booking_slug
    with patch("bookings.models.booking_config.settings") as fake_settings:
        fake_settings.FRONTEND_URL = fake_frontend_url
        assert booking_config.booking_url == f"https://fake.com/hosts/{booking_slug}/"


@pytest.mark.django_db
# ensure weekly available is deleted when host is deleted
def test_weekly_availability_host_cascade():
    booking_config = BookingConfigFactory()
    booking_config_id = booking_config.id

    weekly_available = WeeklyAvailabilityFactory(booking_config=booking_config)

    booking_config.delete()

    assert not WeeklyAvailability.objects.filter(
        booking_config_id=booking_config_id
    ).exists()


# ensure weekly available uniqueness
@pytest.mark.django_db
def test_weekly_available_uniqueness():
    booking_config = BookingConfigFactory()
    start_time = time(9, 0)
    end_time = time(11, 0)
    day = "sat"
    WeeklyAvailabilityFactory(
        booking_config=booking_config,
        start_time=start_time,
        end_time=end_time,
        day=day,
    )
    with pytest.raises(IntegrityError):
        WeeklyAvailabilityFactory(
            booking_config=booking_config,
            start_time=start_time,
            end_time=end_time,
            day=day,
        )
