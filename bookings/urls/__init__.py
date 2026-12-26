from django.urls import path, include

urlpatterns = [
    path("", include("bookings.urls.booking")),
    path("", include("bookings.urls.booking_config")),
]
