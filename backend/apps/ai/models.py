from django.db import models

from config.constants import (
    AI_DIFFICULTY_ADVANCED,
    AI_DIFFICULTY_BEGINNER,
    AI_DIFFICULTY_INTERMEDIATE,
    AI_DIFFICULTY_MASTER,
    AI_ENGINE_MOCK,
    AI_ENGINE_STOCKFISH,
)


class AIGame(models.Model):
    class Difficulty(models.TextChoices):
        BEGINNER = AI_DIFFICULTY_BEGINNER, "Beginner"
        INTERMEDIATE = AI_DIFFICULTY_INTERMEDIATE, "Intermediate"
        ADVANCED = AI_DIFFICULTY_ADVANCED, "Advanced"
        MASTER = AI_DIFFICULTY_MASTER, "Master"

    class PlayerColor(models.TextChoices):
        WHITE = "WHITE", "White"
        BLACK = "BLACK", "Black"

    class EngineName(models.TextChoices):
        STOCKFISH = AI_ENGINE_STOCKFISH, "Stockfish"
        MOCK = AI_ENGINE_MOCK, "Built-in AI"

    game = models.OneToOneField(
        "games.Game",
        on_delete=models.CASCADE,
        related_name="ai_metadata",
    )
    difficulty = models.CharField(
        max_length=16,
        choices=Difficulty.choices,
        default=Difficulty.INTERMEDIATE,
    )
    player_color = models.CharField(
        max_length=8,
        choices=PlayerColor.choices,
        default=PlayerColor.WHITE,
    )
    engine_name = models.CharField(
        max_length=16,
        choices=EngineName.choices,
        default=EngineName.MOCK,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "ai_games"

    def __str__(self) -> str:
        return f"AI Game {self.game_id} ({self.difficulty} - {self.engine_name})"
