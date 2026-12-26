from rest_framework import serializers
from bookings.models import BookingStatus, Booking
from django.conf import settings
from bookings.models import Booking


class BookingReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            "id",
            "client_username",
            "client_email",
            "start_datetime",
            "end_datetime",
            "status",
            "created_at",
        ]


class BookingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Booking
        fields = [
            "client_username",
            "client_email",
            "start_datetime",
            "end_datetime",
        ]
