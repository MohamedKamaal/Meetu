from django.db import models
from uuid import uuid4
from uuid import uuid4
from django.conf import settings

from django.contrib.auth import get_user_model

Host = get_user_model()


class BookingStatus(models.TextChoices):

    CONFIRMED = ("c", "Confirmed")

    CANCELLED = ("ca", "Cancelled")

    COMPLETED = ("co", "Completed")


class Booking(models.Model):
    id = models.UUIDField(primary_key=True, editable=False, default=uuid4)
    host = models.ForeignKey(Host, on_delete=models.PROTECT, related_name="bookings")
    client_username = models.CharField(max_length=200)
    client_email = models.EmailField(max_length=200)
    start_datetime = models.DateTimeField()
    end_datetime = models.DateTimeField()
    status = models.CharField(
        max_length=10, choices=BookingStatus.choices, default=BookingStatus.CONFIRMED
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    google_event_id = models.CharField(max_length=300, blank=True, null=True)
    google_meeting_url = models.URLField(max_length=100, blank=True, null=True)

    class Meta:
        unique_together = (
            "host",
            "google_event_id",
            "google_meeting_url",
            "start_datetime",
            "end_datetime",
        )

    def __str__(self) -> str:
        return f"Booking between host{self.host}and client{self.client_email} with status{self.status}"
