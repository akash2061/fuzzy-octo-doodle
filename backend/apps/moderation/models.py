from django.conf import settings
from django.db import models


class Report(models.Model):
    """Player misconduct or abusive chat report reviewed by administrators."""

    class Status(models.TextChoices):
        PENDING = "PENDING", "Pending"
        REVIEWED = "REVIEWED", "Reviewed"
        DISMISSED = "DISMISSED", "Dismissed"
        ACTION_TAKEN = "ACTION_TAKEN", "Action Taken"

    reporter = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports_filed",
    )
    reported_user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="reports_received",
    )
    reason = models.TextField()
    message_content = models.TextField(blank=True, default="")
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    reviewed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="reports_reviewed",
    )
    resolution_note = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "moderation_reports"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"], name="idx_reports_status"),
            models.Index(fields=["created_at"], name="idx_reports_created"),
        ]

    def __str__(self) -> str:
        return f"Report #{self.id}: {self.reporter_id} -> {self.reported_user_id} ({self.status})"
