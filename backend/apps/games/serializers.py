from rest_framework import serializers

from config.constants import (
    DEFAULT_INCREMENT_SECONDS,
    DEFAULT_INITIAL_SECONDS,
    MAX_INCREMENT_SECONDS,
    MAX_INITIAL_SECONDS,
    MIN_INCREMENT_SECONDS,
    MIN_INITIAL_SECONDS,
    ROOM_CODE_LENGTH,
)

from .models import Game

DRAW_ACTION_OFFER = "OFFER"
DRAW_ACTION_ACCEPT = "ACCEPT"
DRAW_ACTION_DECLINE = "DECLINE"
DRAW_ACTIONS = (DRAW_ACTION_OFFER, DRAW_ACTION_ACCEPT, DRAW_ACTION_DECLINE)


class TimeControlInputSerializer(serializers.Serializer):
    initial_seconds = serializers.IntegerField(
        min_value=MIN_INITIAL_SECONDS,
        max_value=MAX_INITIAL_SECONDS,
        default=DEFAULT_INITIAL_SECONDS,
    )
    increment_seconds = serializers.IntegerField(
        min_value=MIN_INCREMENT_SECONDS,
        max_value=MAX_INCREMENT_SECONDS,
        default=DEFAULT_INCREMENT_SECONDS,
    )


class CreateGameSerializer(serializers.Serializer):
    game_mode = serializers.ChoiceField(
        choices=[Game.Mode.PRIVATE, Game.Mode.ONLINE],
        default=Game.Mode.PRIVATE,
    )
    time_control = TimeControlInputSerializer(required=False)


class JoinGameSerializer(serializers.Serializer):
    room_code = serializers.CharField(
        min_length=4,
        max_length=ROOM_CODE_LENGTH + 4,
    )


class DrawActionSerializer(serializers.Serializer):
    action = serializers.ChoiceField(choices=DRAW_ACTIONS)
