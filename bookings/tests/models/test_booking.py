import pytest 
from bookings.models import BookingConfig, Booking
from hosts.tests.factories import HostFactory, HostWithoutSignalFactory
from bookings.tests.factories import BookingConfigFactory,BookingFactory
from django.db import IntegrityError
from uuid import uuid4
from unittest.mock import patch
from datetime import datetime ,timezone
@pytest.mark.django_db
def test_cant_host_have_same_booking_twice():
    host = HostFactory()

    start_datetime = datetime(2027, 1, 1, 9, 30, tzinfo=timezone.utc)
    end_datetime = datetime(2027, 1, 1, 11, 30, tzinfo=timezone.utc)
    BookingFactory(
        host = host,
        start_datetime=start_datetime,
        end_datetime=end_datetime
    )
    with pytest.raises(IntegrityError):
        BookingFactory(
            host = host,
            start_datetime=start_datetime,
            end_datetime=end_datetime
        )

@pytest.mark.django_db
def test_bookings_get_deleted_when_host_is_deleted():
    host = HostFactory()
    host_id = host.id
    BookingFactory(
        host = host
    )
    host.delete()
    assert not Booking.objects.filter(
        host_id = host_id
    ).exists()