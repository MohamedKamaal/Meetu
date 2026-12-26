from rest_framework import serializers
from bookings.models import BookingConfig

# TODO:handle timezone as choices
class HostBookingConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = BookingConfig
        fields = [
            "timezone",
            "booking_duration_minutes",
            "reminder_minutes",
            "buffer_minutes",
        ]

    def _validate_booking_duration_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("can't set to 0 or minus")
        return value 
    def _validate_reminder_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("can't set to 0 or minus")
        return value
    def _validate_buffer_minutes(self, value):
        if value <= 0:
            raise serializers.ValidationError("can't set to 0 or minus")
        return value