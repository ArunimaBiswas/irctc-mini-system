from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status
from django.db import transaction

from booking.models import Booking
from train.models import Train

# Create your views here.
class BookSeatView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        train_id = request.data.get("train_id")
        seats = request.data.get("seats_booked")

        if not train_id or not seats:
            return Response(
                {"message": "train_id and seats_booked are required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            seats = int(seats)
            if seats <= 0:
                raise ValueError
        except ValueError:
            return Response(
                {"message": "seats_booked must be a positive integer"},
                status=status.HTTP_400_BAD_REQUEST
            )
        try:
            train = Train.objects.select_for_update().get(id=train_id)
        except Train.DoesNotExist:
            return Response(
                {"message": "Train not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if train.available_seats < seats:
            return Response(
                {"message": "Not enough seats available"},
                status=status.HTTP_400_BAD_REQUEST
            )
        train.available_seats -= seats
        train.save()
        booking = Booking.objects.create(
            user=request.user,
            train=train,
            seats_booked=seats
        )
        return Response(
            {
                "message": "Booking confirmed",
                "booking_id": booking.id,
                "train": train.train_no,
                "seats_booked": seats
            },
            status=status.HTTP_201_CREATED
        )

class MyBookingsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        bookings = (
            Booking.objects
            .filter(user=request.user)
            .select_related("train")
            .order_by("-created_at")
        )

        data = []
        for b in bookings:
            data.append({
                "booking_id": b.id,
                "seats_booked": b.seats_booked,
                "created_at": b.created_at,
                "train": {
                    "train_no": b.train.train_no,
                    "name": b.train.name,
                    "source": b.train.source,
                    "destination": b.train.destination,
                    "departure_time": b.train.departure_time,
                    "arrival_time": b.train.arrival_time
                }
            })

        return Response(data, status=status.HTTP_200_OK)
