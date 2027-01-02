from rest_framework import generics
from rest_framework.response import Response
from rest_framework import status
from loguru import logger
from bookings.models import Booking
from bookings.services import AvailabilityService, BookingService
from bookings.serializers import BookingReadSerializer, BookingCreateSerializer
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.exceptions import NotFound
from rest_framework.filters import OrderingFilter, SearchFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.shortcuts import get_object_or_404
from hosts.models import Host

# -------------------------------
# ----------Host Booking---------
# -------------------------------


class BookingAvailableTimesListAPIView(generics.GenericAPIView):

    permission_classes = [AllowAny]

    def get(self, request, *args, **kwargs):
        host_booking_id = self.kwargs["host_booking_id"]
        host = get_object_or_404(
            Host.objects.select_related("booking_config"),
            booking_config__booking_slug=host_booking_id,
        )
        service = AvailabilityService(host)
        available_slots = service.get_available_slots()
        return Response({"available_slots": available_slots}, status=status.HTTP_200_OK)


class BookingCreateAPIView(generics.GenericAPIView):

    permission_classes = [AllowAny]

    serializer_class = BookingCreateSerializer

    def post(self, request, *args, **kwargs):
        host_booking_id = self.kwargs["host_booking_id"]
        host = get_object_or_404(
            Host.objects.select_related("booking_config"),
            booking_config__booking_slug=host_booking_id,
        )
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        booking_service = BookingService(host, AvailabilityService)
        booking_service.create_booking(serializer.validated_data)
        return Response("booking cretead successfully", status=status.HTTP_201_CREATED)


# =======================================
class BookingListAPIView(generics.ListAPIView):
    permission_classes = [IsAuthenticated]
    serializer_class = BookingReadSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = [
        "status",
        "client_email",
    ]
    search_fields = ["client_username", "client_email"]
    ordering_fields = ["start_datetime", "end_datetime"]

    def get_queryset(self):
        return Booking.objects.filter(host=self.request.user)


# TODO:handle destroy bookings
class BookingRetrieveAPIView(generics.RetrieveAPIView):
    permission_classes = [IsAuthenticated]
    serializer = BookingReadSerializer
    lookup_url_kwarg = "booking_id"

    def get_queryset(self):
        return Booking.objects.filter(host=self.request.user)
