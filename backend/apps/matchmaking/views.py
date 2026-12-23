from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsActivePlayer
from config.constants import (
    DEFAULT_INCREMENT_SECONDS,
    DEFAULT_INITIAL_SECONDS,
    QUEUE_STATUS_IDLE,
)

from .serializers import JoinMatchmakingQueueSerializer
from .services import MatchmakingService

matchmaking_service = MatchmakingService()


class MatchmakingQueueView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request):
        queue_state = matchmaking_service.get_queue_status(user=request.user)
        return Response(queue_state, status=status.HTTP_200_OK)

    def post(self, request):
        serializer = JoinMatchmakingQueueSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        time_control = serializer.validated_data.get("time_control") or {}
        queue_state = matchmaking_service.join_queue(
            user=request.user,
            initial_seconds=time_control.get("initial_seconds", DEFAULT_INITIAL_SECONDS),
            increment_seconds=time_control.get("increment_seconds", DEFAULT_INCREMENT_SECONDS),
        )
        return Response(queue_state, status=status.HTTP_200_OK)

    def delete(self, request):
        removed = matchmaking_service.leave_queue(user=request.user)
        return Response(
            {"status": "CANCELLED" if removed else QUEUE_STATUS_IDLE, "removed": removed},
            status=status.HTTP_200_OK,
        )
