from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsActivePlayer
from config.constants import LEADERBOARD_PERIOD_GLOBAL

from .services import RatingService

rating_service = RatingService()


class MyStatisticsView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request):
        statistics = rating_service.get_player_statistics(request.user)
        return Response(statistics, status=status.HTTP_200_OK)


class LeaderboardView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        period = request.query_params.get("period", LEADERBOARD_PERIOD_GLOBAL)
        leaderboard = rating_service.get_leaderboard(period=period)
        return Response(leaderboard, status=status.HTTP_200_OK)


class PlayerRatingView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, player_id: int):
        rating_summary = rating_service.get_player_rating(player_id)
        return Response(rating_summary, status=status.HTTP_200_OK)
