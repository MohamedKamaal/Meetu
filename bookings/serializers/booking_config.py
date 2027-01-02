from rest_framework import serializers
from bookings.models import BookingConfig
from zoneinfo import available_timezones


class HostBookingConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingConfig
        fields = [
            "timezone",
            "booking_duration_minutes",
            "reminder_minutes",
            "buffer_minutes",
        ]

    def validate_booking_duration_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("can't set to 0 or minus")
        return value

    def validate_reminder_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("can't set to 0 or minus")
        return value

    def validate_buffer_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("can't set to 0 or minus")
        return value

    def validate_timezone(self, value):
        if not value in available_timezones():
            raise serializers.ValidationError("This is invalid timezone")
        return value
