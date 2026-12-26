from django.urls import path

from bookings.views import HostBookingConfigRetrieveUpdateAPIView

urlpatterns = [
    path(
        "settings/",
        HostBookingConfigRetrieveUpdateAPIView.as_view(),
        name="BookingConfig-retrieve-update",
    ),
]
