from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework import status

from analytics.mongo import get_top_routes

class TopRoutesView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        data = get_top_routes()
        return Response(data, status=status.HTTP_200_OK)
