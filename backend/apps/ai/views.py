from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsActivePlayer
from apps.games.exceptions import GameDomainError
from apps.games.views import map_domain_error_response
from config.constants import (
    AI_DIFFICULTY_SETTINGS,
    DEFAULT_INCREMENT_SECONDS,
    DEFAULT_INITIAL_SECONDS,
)

from .serializers import AIMoveSerializer, CreateAIGameSerializer, GuestAIMoveSerializer
from .services import AIGameService

ai_game_service = AIGameService()


class AIDifficultyListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response(list(AI_DIFFICULTY_SETTINGS), status=status.HTTP_200_OK)


class CreateAIGameView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = CreateAIGameSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        time_control = serializer.validated_data.get("time_control") or {}
        initial_seconds = time_control.get("initial_seconds", DEFAULT_INITIAL_SECONDS)
        increment_seconds = time_control.get("increment_seconds", DEFAULT_INCREMENT_SECONDS)

        if request.user and request.user.is_authenticated:
            payload = ai_game_service.create_registered_ai_game(
                user=request.user,
                difficulty=serializer.validated_data["difficulty"],
                player_color=serializer.validated_data["player_color"],
                initial_seconds=initial_seconds,
                increment_seconds=increment_seconds,
            )
            return Response(payload, status=status.HTTP_201_CREATED)

        payload = ai_game_service.create_guest_ai_game(
            difficulty=serializer.validated_data["difficulty"],
            player_color=serializer.validated_data["player_color"],
            initial_seconds=initial_seconds,
            increment_seconds=increment_seconds,
        )
        return Response(payload, status=status.HTTP_200_OK)


class GuestAIMoveView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def post(self, request):
        serializer = GuestAIMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            payload = ai_game_service.play_guest_move(
                fen=serializer.validated_data["fen"],
                uci_move=serializer.validated_data["uci"],
                difficulty=serializer.validated_data["difficulty"],
                player_color=serializer.validated_data["player_color"],
                move_history_uci=serializer.validated_data["move_history_uci"],
            )
        except GameDomainError as error:
            return map_domain_error_response(error)

        return Response(payload, status=status.HTTP_200_OK)


class AIGameDetailView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request, game_id):
        try:
            payload = ai_game_service.get_registered_ai_game(game_id=game_id, user=request.user)
        except GameDomainError as error:
            return map_domain_error_response(error)

        return Response(payload, status=status.HTTP_200_OK)


class AIGameMoveView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request, game_id):
        serializer = AIMoveSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            payload = ai_game_service.play_registered_move(
                game_id=game_id,
                user=request.user,
                uci_move=serializer.validated_data.get("uci"),
                from_square=serializer.validated_data.get("from_square"),
                to_square=serializer.validated_data.get("to_square"),
                promotion=serializer.validated_data.get("promotion"),
            )
        except GameDomainError as error:
            return map_domain_error_response(error)

        return Response(payload, status=status.HTTP_200_OK)


class AIGameResignView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request, game_id):
        try:
            payload = ai_game_service.resign_ai_game(game_id=game_id, user=request.user)
        except GameDomainError as error:
            return map_domain_error_response(error)

        return Response(payload, status=status.HTTP_200_OK)
