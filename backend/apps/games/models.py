import uuid

import chess
from django.conf import settings
from django.db import models

from config.constants import (
    DEFAULT_INCREMENT_SECONDS,
    DEFAULT_INITIAL_SECONDS,
    MILLISECONDS_PER_SECOND,
    ROOM_CODE_LENGTH,
)


class Game(models.Model):
    class Mode(models.TextChoices):
        ONLINE = "ONLINE", "Online"
        PRIVATE = "PRIVATE", "Private"
        AI = "AI", "AI"
        LOCAL = "LOCAL", "Local"

    class Status(models.TextChoices):
        WAITING = "WAITING", "Waiting"
        ACTIVE = "ACTIVE", "Active"
        COMPLETED = "COMPLETED", "Completed"
        CANCELLED = "CANCELLED", "Cancelled"

    class Result(models.TextChoices):
        ONGOING = "ONGOING", "Ongoing"
        WHITE_WIN = "WHITE_WIN", "White Win"
        BLACK_WIN = "BLACK_WIN", "Black Win"
        DRAW = "DRAW", "Draw"

    class Termination(models.TextChoices):
        NONE = "NONE", "None"
        CHECKMATE = "CHECKMATE", "Checkmate"
        STALEMATE = "STALEMATE", "Stalemate"
        INSUFFICIENT_MATERIAL = "INSUFFICIENT_MATERIAL", "Insufficient Material"
        REPETITION = "REPETITION", "Repetition"
        FIFTY_MOVE = "FIFTY_MOVE", "Fifty-Move Rule"
        DRAW_AGREEMENT = "DRAW_AGREEMENT", "Draw Agreement"
        RESIGNATION = "RESIGNATION", "Resignation"
        TIMEOUT = "TIMEOUT", "Timeout"
        ABANDONMENT = "ABANDONMENT", "Abandonment"
        CANCELLED = "CANCELLED", "Cancelled"

    class TimeControlCategory(models.TextChoices):
        BULLET = "BULLET", "Bullet"
        BLITZ = "BLITZ", "Blitz"
        RAPID = "RAPID", "Rapid"
        CLASSICAL = "CLASSICAL", "Classical"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    white_player = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="games_as_white",
    )
    black_player = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="games_as_black",
    )
    mode = models.CharField(
        max_length=16,
        choices=Mode.choices,
        default=Mode.PRIVATE,
    )
    is_rated = models.BooleanField(default=False)
    ratings_applied = models.BooleanField(default=False)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.WAITING,
    )
    result = models.CharField(
        max_length=16,
        choices=Result.choices,
        default=Result.ONGOING,
    )
    termination = models.CharField(
        max_length=32,
        choices=Termination.choices,
        default=Termination.NONE,
    )
    winner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="games_won",
    )
    room_code = models.CharField(
        max_length=ROOM_CODE_LENGTH + 4,
        unique=True,
        null=True,
        blank=True,
    )
    time_control_category = models.CharField(
        max_length=16,
        choices=TimeControlCategory.choices,
        default=TimeControlCategory.RAPID,
    )
    initial_seconds = models.IntegerField(default=DEFAULT_INITIAL_SECONDS)
    increment_seconds = models.IntegerField(default=DEFAULT_INCREMENT_SECONDS)
    white_time_remaining_ms = models.BigIntegerField(
        default=DEFAULT_INITIAL_SECONDS * MILLISECONDS_PER_SECOND,
    )
    black_time_remaining_ms = models.BigIntegerField(
        default=DEFAULT_INITIAL_SECONDS * MILLISECONDS_PER_SECOND,
    )
    current_fen = models.CharField(max_length=128, default=chess.STARTING_FEN)
    move_count = models.IntegerField(default=0)
    last_move_uci = models.CharField(max_length=10, blank=True, default="")
    draw_offered_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="pending_draw_offers",
    )
    white_disconnected_at = models.DateTimeField(null=True, blank=True)
    black_disconnected_at = models.DateTimeField(null=True, blank=True)
    turn_started_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    pgn = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "games"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["status"], name="idx_games_status"),
            models.Index(fields=["mode"], name="idx_games_mode"),
            models.Index(fields=["room_code"], name="idx_games_room_code"),
            models.Index(fields=["created_at"], name="idx_games_created"),
            models.Index(fields=["white_player", "status"], name="idx_games_white_status"),
            models.Index(fields=["black_player", "status"], name="idx_games_black_status"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(initial_seconds__gte=0),
                name="chk_games_initial_seconds_nonneg",
            ),
            models.CheckConstraint(
                condition=models.Q(increment_seconds__gte=0),
                name="chk_games_increment_seconds_nonneg",
            ),
            models.CheckConstraint(
                condition=models.Q(move_count__gte=0),
                name="chk_games_move_count_nonneg",
            ),
        ]

    def is_participant(self, user_id: int | None) -> bool:
        if user_id is None:
            return False
        return user_id in (self.white_player_id, self.black_player_id)

    def get_player_color(self, user_id: int | None) -> str | None:
        if user_id is None:
            return None
        if user_id == self.white_player_id:
            return "WHITE"
        if user_id == self.black_player_id:
            return "BLACK"
        return None

    def __str__(self) -> str:
        return f"Game {self.id} ({self.mode} - {self.status})"


class Move(models.Model):
    class Color(models.TextChoices):
        WHITE = "WHITE", "White"
        BLACK = "BLACK", "Black"

    game = models.ForeignKey(
        Game,
        on_delete=models.CASCADE,
        related_name="moves",
    )
    move_number = models.IntegerField()
    player = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="chess_moves",
    )
    color = models.CharField(max_length=8, choices=Color.choices)
    uci = models.CharField(max_length=10)
    notation = models.CharField(max_length=20)
    fen_after = models.CharField(max_length=128)
    time_remaining_ms = models.BigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "moves"
        ordering = ["move_number"]
        constraints = [
            models.UniqueConstraint(
                fields=["game", "move_number"],
                name="uniq_moves_game_move_number",
            ),
        ]
        indexes = [
            models.Index(fields=["game", "move_number"], name="idx_moves_game_ply"),
        ]

    def __str__(self) -> str:
        return f"Game {self.game_id} #{self.move_number}: {self.notation}"
