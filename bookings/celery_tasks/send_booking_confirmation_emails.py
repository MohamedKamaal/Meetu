from common import send_mail
from celery import shared_task
from bookings.models import Booking
from django.conf import settings


@shared_task(autoretry_for=(Exception,), max_retries=3)
def send_confirmation_email(booking_id: str, recipient: str):
    try:
        booking = Booking.objects.select_related("host").get(id=booking_id)
    except Booking.DoesNotExist:
        return

    context = {"booking": booking}
    from_email = settings.DEFAULT_FROM_EMAIL
    if recipient == "client":
        subject = "Your MeetU booking is confirmed"
        html_template = (
            "bookings/emails/booking_confirmation/client_booking_confirmation.html"
        )
        text_template = (
            "bookings/emails/booking_confirmation/client_booking_confirmation.txt"
        )

        to = [booking.client_email]
    elif recipient == "host":
        subject = "New booking received"
        html_template = (
            "bookings/emails/booking_confirmation/host_booking_confirmation.html"
        )

        text_template = (
            "bookings/emails/booking_confirmation/host_booking_confirmation.txt"
        )

        to = [booking.host.email]

    # send mail
    send_mail(subject, text_template, html_template, context, from_email, to)
