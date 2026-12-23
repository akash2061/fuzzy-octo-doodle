from rest_framework import serializers

from apps.games.serializers import TimeControlInputSerializer


class JoinMatchmakingQueueSerializer(serializers.Serializer):
    time_control = TimeControlInputSerializer(required=False)
