from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import time

from .models import Train
from .serializer import TrainSerializer
from analytics.mongo import log_search

class TrainSearchView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        source = request.GET.get("source")
        destination = request.GET.get("destination")
        limit = int(request.GET.get("limit", 10))
        offset = int(request.GET.get("offset", 0))

        if not source or not destination:
            return Response(
                {"message": "source and destination are required"},
                status=400
            )

        start = time.time()

        qs = (
            Train.objects
            .filter(source=source, destination=destination)
            .order_by("departure_time")
        )

        total = qs.count()
        qs = qs[offset: offset + limit]

        data = TrainSerializer(qs, many=True).data

        exec_time = int((time.time() - start) * 1000)
        try:
            log_search(
                endpoint="/api/train/search/",
                params=request.GET.dict(),
                user_id=request.user.id,
                execution_time=exec_time
            )
        except Exception:
            pass

        return Response({
            "count": total,
            "results": data
        }
    )

# train/views.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from rest_framework import status

from .models import Train
from .serializer import TrainSerializer


class AdminTrainUpsertView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        train_no = request.data.get("train_no")

        if not train_no:
            return Response(
                {"message": "train_no is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        train = Train.objects.filter(train_no=train_no).first()

        serializer = TrainSerializer(
            instance=train,
            data=request.data
        )

        serializer.is_valid(raise_exception=True)
        serializer.save()

        return Response(
            {
                "message": "Train created" if train is None else "Train updated",
                "data": serializer.data
            },
            status=status.HTTP_201_CREATED if train is None else status.HTTP_200_OK
        )
