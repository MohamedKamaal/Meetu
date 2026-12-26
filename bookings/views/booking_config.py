from rest_framework.generics import GenericAPIView
from rest_framework.response import Response
from rest_framework import status
from loguru import logger
from bookings.services import GoogleCalendarClient
from bookings.serializers import HostBookingConfigSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import NotFound


# -------------------------------
# ----------Host BookingConfig---------
# -------------------------------
class HostBookingConfigRetrieveUpdateAPIView(GenericAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = HostBookingConfigSerializer

    def get(self, request, *args, **kwargs):
        host = request.user
        if not host:
            raise NotFound()
        if not hasattr(host, "booking_config"):
            raise NotFound()
        booking_config = host.booking_config
        serializer = self.get_serializer(booking_config)
        return Response(data=serializer.data, status=status.HTTP_200_OK)

    def patch(self, request, *args, **kwargs):
        BookingConfig = request.user
        if not BookingConfig:
            raise NotFound()
        serializer = self.get_serializer(
            data=request.data, instance=BookingConfig, partial=True
        )
        serializer.is_valid(raise_exception=True)
        return Response(data=serializer.data, status=status.HTTP_200_OK)
