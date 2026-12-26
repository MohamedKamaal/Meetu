from django.urls import path
from bookings.views import (
    BookingListAPIView,
    BookingRetrieveAPIView,
    BookingAvailableTimesListAPIView,
    BookingCreateAPIView,
)

urlpatterns = [
    path(
        "<uuid:host_booking_id>/",
        BookingAvailableTimesListAPIView.as_view(),
        name="booking-available_slots-list",
    ),
    path(
        "<uuid:host_booking_id>/book/",
        BookingCreateAPIView.as_view(),
        name="booking-create",
    ),
    path("bookings/", BookingListAPIView.as_view(), name="bookings-list"),
    path(
        "bookings/<int:booking_id>/",
        BookingRetrieveAPIView.as_view(),
        name="bookings-retrieve",
    ),
]
