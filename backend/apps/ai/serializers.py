from rest_framework import serializers

from apps.games.serializers import TimeControlInputSerializer
from config.constants import AI_DIFFICULTY_INTERMEDIATE

from .models import AIGame


class CreateAIGameSerializer(serializers.Serializer):
    difficulty = serializers.ChoiceField(
        choices=AIGame.Difficulty.choices,
        default=AI_DIFFICULTY_INTERMEDIATE,
    )
    player_color = serializers.ChoiceField(
        choices=AIGame.PlayerColor.choices,
        default=AIGame.PlayerColor.WHITE,
    )
    time_control = TimeControlInputSerializer(required=False)


class AIMoveSerializer(serializers.Serializer):
    uci = serializers.CharField(min_length=4, max_length=5, required=False)
    from_square = serializers.CharField(min_length=2, max_length=2, required=False)
    to_square = serializers.CharField(min_length=2, max_length=2, required=False)
    promotion = serializers.CharField(min_length=1, max_length=1, required=False, allow_blank=True)


class GuestAIMoveSerializer(serializers.Serializer):
    fen = serializers.CharField(max_length=128)
    uci = serializers.CharField(min_length=4, max_length=5)
    difficulty = serializers.ChoiceField(choices=AIGame.Difficulty.choices)
    player_color = serializers.ChoiceField(
        choices=AIGame.PlayerColor.choices,
        default=AIGame.PlayerColor.WHITE,
    )
    move_history_uci = serializers.ListField(
        child=serializers.CharField(min_length=4, max_length=5),
        required=False,
        default=list,
    )
