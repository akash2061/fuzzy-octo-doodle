from django.conf import settings
from django.db import models


class MatchmakingQueueEntry(models.Model):
    class Status(models.TextChoices):
        WAITING = "WAITING", "Waiting"
        MATCHED = "MATCHED", "Matched"
        CANCELLED = "CANCELLED", "Cancelled"

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="matchmaking_entries",
    )
    rating_snapshot = models.IntegerField()
    initial_seconds = models.IntegerField()
    increment_seconds = models.IntegerField()
    time_control_category = models.CharField(max_length=16)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.WAITING,
    )
    matched_game = models.ForeignKey(
        "games.Game",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="matchmaking_entries",
    )
    enqueued_at = models.DateTimeField()
    matched_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "matchmaking_queue"
        ordering = ["enqueued_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["user"],
                condition=models.Q(status="WAITING"),
                name="uniq_matchmaking_waiting_user",
            ),
        ]
        indexes = [
            models.Index(
                fields=["status", "initial_seconds", "increment_seconds", "rating_snapshot"],
                name="idx_mm_search",
            ),
        ]

    def __str__(self) -> str:
        return f"Queue #{self.id}: user={self.user_id} ({self.rating_snapshot}) {self.status}"
