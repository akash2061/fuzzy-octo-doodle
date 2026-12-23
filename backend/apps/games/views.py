from django.http import HttpResponse
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsActivePlayer
from config.constants import (
    DEFAULT_INCREMENT_SECONDS,
    DEFAULT_INITIAL_SECONDS,
    TIME_CONTROL_PRESETS,
)

from .broadcaster import broadcast_game_state
from .exceptions import (
    GameDomainError,
    GameNotFoundError,
    GamePermissionError,
    StaleMoveError,
)
from .serializers import (
    CreateGameSerializer,
    DrawActionSerializer,
    JoinGameSerializer,
)
from .services import GameService

game_service = GameService()


def map_domain_error_response(error: GameDomainError) -> Response:
    if isinstance(error, GameNotFoundError):
        http_status = status.HTTP_404_NOT_FOUND
    elif isinstance(error, GamePermissionError):
        http_status = status.HTTP_403_FORBIDDEN
    elif isinstance(error, StaleMoveError):
        http_status = status.HTTP_409_CONFLICT
    else:
        http_status = status.HTTP_400_BAD_REQUEST
    return Response({"detail": error.message, "code": error.code}, status=http_status)


class TimeControlPresetListView(APIView):
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request):
        return Response(list(TIME_CONTROL_PRESETS), status=status.HTTP_200_OK)


class CreateGameView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request):
        serializer = CreateGameSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        time_control = serializer.validated_data.get("time_control") or {}
        try:
            created_game = game_service.create_game(
                creator=request.user,
                game_mode=serializer.validated_data["game_mode"],
                initial_seconds=time_control.get("initial_seconds", DEFAULT_INITIAL_SECONDS),
                increment_seconds=time_control.get("increment_seconds", DEFAULT_INCREMENT_SECONDS),
            )
        except GameDomainError as error:
            return map_domain_error_response(error)

        return Response(
            game_service.build_game_state_payload(created_game),
            status=status.HTTP_201_CREATED,
        )


class JoinGameView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request):
        serializer = JoinGameSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            joined_game = game_service.join_game_by_code(
                joining_user=request.user,
                room_code=serializer.validated_data["room_code"],
            )
        except GameDomainError as error:
            return map_domain_error_response(error)

        state_payload = game_service.build_game_state_payload(joined_game)
        broadcast_game_state(str(joined_game.id), state_payload)
        return Response(state_payload, status=status.HTTP_200_OK)


class ActiveGamesListView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request):
        active_games = game_service.list_active_games_for_user(request.user)
        payload = [game_service.build_game_state_payload(game) for game in active_games]
        return Response(payload, status=status.HTTP_200_OK)


class GameDetailView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request, game_id):
        try:
            game, did_end = game_service.get_game_for_participant(game_id, request.user)
        except GameDomainError as error:
            return map_domain_error_response(error)

        state_payload = game_service.build_game_state_payload(game)
        if did_end:
            broadcast_game_state(str(game.id), state_payload)
        return Response(state_payload, status=status.HTTP_200_OK)


class ResignGameView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request, game_id):
        try:
            updated_game = game_service.resign_game(game_id=game_id, user=request.user)
        except GameDomainError as error:
            return map_domain_error_response(error)

        state_payload = game_service.build_game_state_payload(updated_game)
        broadcast_game_state(str(updated_game.id), state_payload)
        return Response(state_payload, status=status.HTTP_200_OK)


class DrawActionView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request, game_id):
        serializer = DrawActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            updated_game = game_service.handle_draw_action(
                game_id=game_id,
                user=request.user,
                action=serializer.validated_data["action"],
            )
        except GameDomainError as error:
            return map_domain_error_response(error)

        state_payload = game_service.build_game_state_payload(updated_game)
        broadcast_game_state(str(updated_game.id), state_payload)
        return Response(state_payload, status=status.HTTP_200_OK)


class CheckGameTimeoutView(APIView):
    permission_classes = [IsActivePlayer]

    def post(self, request, game_id):
        try:
            game, did_end = game_service.get_game_for_participant(game_id, request.user)
        except GameDomainError as error:
            return map_domain_error_response(error)

        state_payload = game_service.build_game_state_payload(game)
        if did_end:
            broadcast_game_state(str(game.id), state_payload)
        return Response(state_payload, status=status.HTTP_200_OK)


class MyGamesHistoryView(APIView):
    permission_classes = [IsActivePlayer]

    def get(self, request):
        history_rows = game_service.list_completed_games_for_user(request.user)
        return Response(history_rows, status=status.HTTP_200_OK)


class GameRecordView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, game_id):
        try:
            game = game_service.get_game_record(game_id, requesting_user=request.user)
        except GameDomainError as error:
            return map_domain_error_response(error)

        return Response(game_service.build_game_record_payload(game), status=status.HTTP_200_OK)


class GamePgnExportView(APIView):
    permission_classes = [AllowAny]

    def get(self, request, game_id):
        try:
            game = game_service.get_game_record(game_id, requesting_user=request.user)
        except GameDomainError as error:
            return map_domain_error_response(error)

        response = HttpResponse(game.pgn, content_type="application/x-chess-pgn")
        response["Content-Disposition"] = f'attachment; filename="game-{game.id}.pgn"'
        return response
