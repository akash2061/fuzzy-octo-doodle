from django.contrib.auth import get_user_model
from django.db import transaction
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError

from .models import Report

User = get_user_model()


class ModerationService:
    @staticmethod
    def _get_user_or_not_found(user_id: int, error_message: str) -> User:
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            raise NotFound(error_message)

    @classmethod
    def create_report(
        cls,
        *,
        reporter: User,
        reported_user_id: int,
        reason: str,
        message_content: str = "",
    ) -> Report:
        if reporter.id == reported_user_id:
            raise ValidationError({"reported_user_id": "You cannot report yourself."})

        reported_user = cls._get_user_or_not_found(reported_user_id, "Reported user not found.")
        return Report.objects.create(
            reporter=reporter,
            reported_user=reported_user,
            reason=reason.strip(),
            message_content=message_content.strip(),
        )

    @staticmethod
    def review_report(
        *,
        admin_user: User,
        report_id: int,
        status: str,
        resolution_note: str = "",
    ) -> Report:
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

    @classmethod
    @transaction.atomic
    def suspend_user(cls, *, admin_user: User, target_user_id: int) -> User:
        if admin_user.id == target_user_id:
            raise ValidationError({"detail": "Administrators cannot suspend their own account."})

        target_user = cls._get_user_or_not_found(target_user_id, "User not found.")
        target_user.status = User.Status.SUSPENDED
        target_user.save(update_fields=["status", "updated_at"])
        return target_user

    @classmethod
    @transaction.atomic
    def restore_user(cls, *, target_user_id: int) -> User:
        target_user = cls._get_user_or_not_found(target_user_id, "User not found.")
        target_user.status = User.Status.ACTIVE
        target_user.save(update_fields=["status", "updated_at"])
        return target_user
