from rest_framework import serializers


class SubmitPuzzleAttemptSerializer(serializers.Serializer):
    uci = serializers.CharField(min_length=4, max_length=5, required=False)
    moves = serializers.ListField(
        child=serializers.CharField(min_length=4, max_length=5),
        required=False,
    )

    def validate(self, attrs):
        if not attrs.get("uci") and not attrs.get("moves"):
            raise serializers.ValidationError("Provide either uci or moves.")
        return attrs
