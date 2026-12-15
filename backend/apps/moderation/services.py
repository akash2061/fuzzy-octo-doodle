from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError

from .models import Report

User = get_user_model()


class ModerationService:
    """Business logic for player reports and administrator account moderation."""

    @staticmethod
    def create_report(*, reporter: User, reported_user_id: int, reason: str, message_content: str = "") -> Report:
        if reporter.id == reported_user_id:
            raise ValidationError({"reported_user_id": "You cannot report yourself."})

        try:
            target = User.objects.get(pk=reported_user_id)
        except User.DoesNotExist:
            raise NotFound("Reported user not found.")

        return Report.objects.create(
            reporter=reporter,
            reported_user=target,
            reason=reason.strip(),
            message_content=message_content.strip(),
        )

    @staticmethod
    def review_report(*, admin_user: User, report_id: int, status: str, resolution_note: str = "") -> Report:
        try:
            report = Report.objects.select_related("reporter", "reported_user").get(pk=report_id)
        except Report.DoesNotExist:
            raise NotFound("Report not found.")

        report.status = status
        report.resolution_note = resolution_note.strip()
        report.reviewed_by = admin_user
        report.reviewed_at = timezone.now()
        report.save(update_fields=["status", "resolution_note", "reviewed_by", "reviewed_at"])
        return report

    @staticmethod
    @transaction.atomic
    def suspend_user(*, admin_user: User, target_user_id: int) -> User:
        if admin_user.id == target_user_id:
            raise ValidationError({"detail": "Administrators cannot suspend their own account."})

        try:
            target = User.objects.get(pk=target_user_id)
        except User.DoesNotExist:
            raise NotFound("User not found.")

        target.status = User.Status.SUSPENDED
        target.save(update_fields=["status", "updated_at"])
        return target

    @staticmethod
    @transaction.atomic
    def restore_user(*, target_user_id: int) -> User:
        try:
            target = User.objects.get(pk=target_user_id)
        except User.DoesNotExist:
            raise NotFound("User not found.")

        target.status = User.Status.ACTIVE
        target.save(update_fields=["status", "updated_at"])
        return target
