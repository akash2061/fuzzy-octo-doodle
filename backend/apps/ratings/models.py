from django.conf import settings
from django.db import models


class RatingHistory(models.Model):
    class Outcome(models.TextChoices):
        WIN = "WIN", "Win"
        LOSS = "LOSS", "Loss"
        DRAW = "DRAW", "Draw"

    game = models.ForeignKey(
        "games.Game",
        on_delete=models.CASCADE,
        related_name="rating_history",
    )
    player = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="rating_history",
    )
    opponent = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="+",
    )
    old_rating = models.IntegerField()
    new_rating = models.IntegerField()
    rating_delta = models.IntegerField()
    outcome = models.CharField(max_length=8, choices=Outcome.choices)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "rating_history"
        ordering = ["-created_at"]
        constraints = [
            models.UniqueConstraint(
                fields=["game", "player"],
                name="uniq_rating_history_game_player",
            ),
        ]
        indexes = [
            models.Index(fields=["player", "created_at"], name="idx_rating_hist_player_time"),
            models.Index(fields=["created_at"], name="idx_rating_hist_created"),
        ]

    def __str__(self) -> str:
        return f"{self.player_id}: {self.old_rating} -> {self.new_rating} ({self.outcome})"
