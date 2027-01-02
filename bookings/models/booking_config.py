from django.db import models
from uuid import uuid4

from django.conf import settings

from django.contrib.auth import get_user_model
Host = get_user_model()


class BookingConfig(models.Model):
    """ configure settings for host """
    host = models.OneToOneField(
        Host, on_delete=models.CASCADE, related_name="booking_config"
    )
    booking_slug = models.SlugField(default=uuid4, unique=True)
    calendar_id = models.CharField(max_length=300, blank=True, null=True)
    timezone = models.CharField(max_length=50, default="UTC")
    booking_duration_minutes = models.IntegerField(
        help_text="in minutes", db_default=30
    )
    buffer_minutes = models.IntegerField(help_text="in minutes", db_default=10)
    reminder_minutes = models.IntegerField(help_text="in minutes", db_default=30)

    @property
    def booking_url(self):
        return f"{settings.FRONTEND_URL.rstrip('/')}/hosts/{self.booking_slug}/"

    def __str__(self) -> str:
        return f"BookingConfig {self.host} {self.booking_url}"


class DayOfWeek(models.TextChoices):
    MONDAY = "mon", "Monday"
    TUESDAY = "tue", "Tuesday"
    WEDNESDAY = "wed", "Wednesday"
    THURSDAY = "thu", "Thursday"
    FRIDAY = "fri", "Friday"
    SATURDAY = "sat", "Saturday"
    SUNDAY = "sun", "Sunday"


class WeeklyAvailability(models.Model):
    """ stores host available times daily in host timezone """
    booking_config = models.ForeignKey(
        BookingConfig, on_delete=models.CASCADE, related_name="free_intervals"
    )
    day = models.CharField(max_length=3, choices=DayOfWeek.choices)
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        unique_together = ("booking_config", "day", "start_time", "end_time")

    def __str__(self) -> str:
        return (
            f"BookingConfig {self.booking_config.host} {self.day} "
            f"from {self.start_time} to {self.end_time}"
        )