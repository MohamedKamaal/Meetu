import factory
from bookings.models import BookingConfig, WeeklyAvailability, DayOfWeek, Booking
from hosts.tests.factories import HostWithoutSignalFactory
from pytest_factoryboy import register
from datetime import time, datetime, timezone
@register
class BookingConfigFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = BookingConfig
        
    host = factory.SubFactory(HostWithoutSignalFactory)
    
 
    
@register    
class WeeklyAvailabilityFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = WeeklyAvailability
    
    booking_config = factory.SubFactory(BookingConfigFactory)
    day = factory.Iterator(DayOfWeek.values)

    start_time = time(9, 0)
    end_time = time(17, 0)

@register    
class BookingFactory(factory.django.DjangoModelFactory):
    class Meta:
        model = Booking
    
    host = factory.SubFactory(HostWithoutSignalFactory)
    client_username = factory.Faker("user_name")
    client_email = factory.Faker("email")
    start_datetime = datetime(2027, 1, 1, 9, 30, tzinfo=timezone.utc)
    end_datetime = datetime(2027, 1, 1, 11, 30, tzinfo=timezone.utc)