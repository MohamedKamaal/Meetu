from django.contrib import admin
from bookings.models import BookingConfig, Booking, WeeklyAvailability

# Register your models here.

admin.site.register(BookingConfig)
admin.site.register(Booking)
admin.site.register(WeeklyAvailability)
