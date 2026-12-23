from django.conf import settings
from django.db import models


class Puzzle(models.Model):
    class Difficulty(models.TextChoices):
        BEGINNER = "BEGINNER", "Beginner"
        INTERMEDIATE = "INTERMEDIATE", "Intermediate"
        ADVANCED = "ADVANCED", "Advanced"

    title = models.CharField(max_length=120, unique=True)
    fen = models.CharField(max_length=128)
    solution_uci = models.JSONField(default=list)
    difficulty = models.CharField(
        max_length=16,
        choices=Difficulty.choices,
        default=Difficulty.BEGINNER,
    )
    theme = models.CharField(max_length=64, default="Tactics")
    hint = models.CharField(max_length=255, blank=True, default="")
    puzzle_date = models.DateField(null=True, blank=True, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "puzzles"
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.title} ({self.difficulty})"


class PuzzleAttempt(models.Model):
    puzzle = models.ForeignKey(
        Puzzle,
        on_delete=models.CASCADE,
        related_name="attempts",
    )
    player = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="puzzle_attempts",
    )
    submitted_moves = models.JSONField(default=list)
    is_correct = models.BooleanField(default=False)
    attempted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "puzzle_attempts"
        ordering = ["-attempted_at"]
        indexes = [
            models.Index(fields=["player", "attempted_at"], name="idx_puzzle_att_player_time"),
        ]

    def __str__(self) -> str:
        return f"Attempt #{self.id}: user={self.player_id} puzzle={self.puzzle_id} ({self.is_correct})"
