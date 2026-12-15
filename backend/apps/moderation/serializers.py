from rest_framework import serializers

from .models import Report


class CreateReportSerializer(serializers.Serializer):
    reported_user_id = serializers.IntegerField(min_value=1)
    reason = serializers.CharField(min_length=3, max_length=1000)
    message_content = serializers.CharField(max_length=1000, required=False, allow_blank=True, default="")


class ReviewReportSerializer(serializers.Serializer):
    status = serializers.ChoiceField(
        choices=[
            Report.Status.REVIEWED,
            Report.Status.DISMISSED,
            Report.Status.ACTION_TAKEN,
        ]
    )
    resolution_note = serializers.CharField(max_length=1000, required=False, allow_blank=True, default="")


class ReportSerializer(serializers.ModelSerializer):
    reporter_username = serializers.CharField(source="reporter.username", read_only=True)
    reported_username = serializers.CharField(source="reported_user.username", read_only=True)
    reported_user_status = serializers.CharField(source="reported_user.status", read_only=True)
    reviewed_by_username = serializers.CharField(source="reviewed_by.username", read_only=True, default=None)

    class Meta:
        model = Report
        fields = (
            "id",
            "reporter",
            "reporter_username",
            "reported_user",
            "reported_username",
            "reported_user_status",
            "reason",
            "message_content",
            "status",
            "reviewed_by",
            "reviewed_by_username",
            "resolution_note",
            "created_at",
            "reviewed_at",
        )
