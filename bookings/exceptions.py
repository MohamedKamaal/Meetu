from rest_framework.exceptions import APIException


class AlreadyBooked(APIException):
    status_code = 400
    default_code = "already_booked"
    default_detail = "this interval is already booked"


class InvalidBooking(APIException):
    status_code = 400
    default_code = "invalid_booked"
    default_detail = "this interval isn't available for booking"
