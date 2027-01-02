from datetime import datetime, timedelta
from bookings.models import Booking
from bookings.tasks import (
    create_booking_event,
    send_confirmation_email,
    send_reminder_email,
)
from django.db import transaction
from django.core.cache import cache 
from bookings.exceptions import (
    AlreadyBooked,
    InvalidBooking
)
from hosts.models import Host
from common import CacheKeys
class BookingService:
    def __init__(self, host, available_service):
        self.host = host
        self.available_service = available_service(host)

    def _get_available_slots(self):
        available_slots = self.available_service.get_available_slots()
        return available_slots

    def _validate_booking(
        self, start_datetime, end_datetime, start_time, end_time, available_slots
    ):

        # check already booked
        booking = Booking.objects.filter(
            host=self.host,
            start_datetime=start_datetime,
            end_datetime=end_datetime,
        ).first()
        if booking:
            raise AlreadyBooked()

        booking_date = start_datetime.strftime("%Y-%m-%d")
        if not booking_date in available_slots:
            raise InvalidBooking()
        available_periods = available_slots[booking_date].get("periods")
        if not available_periods:
            raise InvalidBooking()
        if not [start_time, end_time] in available_periods:
            raise InvalidBooking()

    def _after_commit(self, booking):
        # invalidate cache
        self._invalidate_cache()
        # create event
        create_booking_event.delay(booking.id)
        # send emails
        send_confirmation_email.delay(booking.id, recipient="client")
        send_confirmation_email.delay(booking.id, recipient="host")
        # create reminder tasks
        reminder_minutes = timedelta(minutes=self.host.booking_config.reminder_minutes)
        time_reminder = booking.start_datetime - reminder_minutes
        send_reminder_email.apply_async(args=[booking.id, "client"], eta=time_reminder)
        send_reminder_email.apply_async(args=[booking.id, "host"], eta=time_reminder)

    def _invalidate_cache(self):
        cache.delete(CacheKeys.busy_times(self.host.id))
        cache.delete(CacheKeys.availability_slots(self.host.id))

        
    def create_booking(self, validated_data):
        """
        1- validate incoming booking
        2- create booking
        3- send emails to host and client
        4- create reminder tasks
        """
        # get available slots
        available_slots = self._get_available_slots()

        client_username = validated_data["client_username"]
        client_email = validated_data["client_email"]
        start_datetime = validated_data["start_datetime"]
        end_datetime = validated_data["end_datetime"]
        start_time = start_datetime.time()
        end_time = end_datetime.time()
        with transaction.atomic():
            host = Host.objects.select_for_update().get(id = self.host.id)
            # validate booking
            self._validate_booking(
                start_datetime, end_datetime, start_time, end_time, available_slots
            )
            # create booking
            booking = Booking.objects.create(
                host=host,
                client_username=client_username,
                client_email=client_email,
                start_datetime=start_datetime,
                end_datetime=end_datetime,
            )
            transaction.on_commit(lambda: self._after_commit(booking))
