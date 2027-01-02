from django.db.models.signals import post_save

from django.dispatch import receiver

from hosts.models import Host
from bookings.models import BookingConfig


@receiver(post_save, sender=Host)
def create_host_BookingConfig(sender, instance, created, **kwargs):
    if created:
        BookingConfig.objects.create(host=instance)

