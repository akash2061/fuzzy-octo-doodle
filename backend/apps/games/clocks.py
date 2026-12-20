from dataclasses import dataclass
from datetime import datetime

from config.constants import (
    BLITZ_MAX_ESTIMATED_SECONDS,
    BULLET_MAX_ESTIMATED_SECONDS,
    ESTIMATED_MOVES_FOR_TIME_CONTROL,
    MILLISECONDS_PER_SECOND,
    RAPID_MAX_ESTIMATED_SECONDS,
)

from .engine import COLOR_BLACK, COLOR_WHITE

CATEGORY_BULLET = "BULLET"
CATEGORY_BLITZ = "BLITZ"
CATEGORY_RAPID = "RAPID"
CATEGORY_CLASSICAL = "CLASSICAL"


@dataclass(frozen=True)
class ClockSnapshot:
    white_time_remaining_ms: int
    black_time_remaining_ms: int
    flagged_color: str | None


def classify_time_control(initial_seconds: int, increment_seconds: int) -> str:
    estimated_seconds = initial_seconds + (ESTIMATED_MOVES_FOR_TIME_CONTROL * increment_seconds)
    if estimated_seconds <= BULLET_MAX_ESTIMATED_SECONDS:
        return CATEGORY_BULLET
    if estimated_seconds <= BLITZ_MAX_ESTIMATED_SECONDS:
        return CATEGORY_BLITZ
    if estimated_seconds <= RAPID_MAX_ESTIMATED_SECONDS:
        return CATEGORY_RAPID
    return CATEGORY_CLASSICAL


def elapsed_milliseconds(started_at: datetime | None, current_time: datetime) -> int:
    if started_at is None:
        return 0
    delta_seconds = (current_time - started_at).total_seconds()
    if delta_seconds <= 0:
        return 0
    return int(delta_seconds * MILLISECONDS_PER_SECOND)


def compute_clock_snapshot(
    *,
    white_remaining_ms: int,
    black_remaining_ms: int,
    active_turn: str,
    turn_started_at: datetime | None,
    current_time: datetime,
    is_active: bool,
) -> ClockSnapshot:
    if not is_active or turn_started_at is None:
        return ClockSnapshot(
            white_time_remaining_ms=max(0, white_remaining_ms),
            black_time_remaining_ms=max(0, black_remaining_ms),
            flagged_color=None,
        )

    elapsed_ms = elapsed_milliseconds(turn_started_at, current_time)
    if active_turn == COLOR_WHITE:
        updated_white_ms = max(0, white_remaining_ms - elapsed_ms)
        flagged = COLOR_WHITE if updated_white_ms == 0 else None
        return ClockSnapshot(
            white_time_remaining_ms=updated_white_ms,
            black_time_remaining_ms=max(0, black_remaining_ms),
            flagged_color=flagged,
        )

    updated_black_ms = max(0, black_remaining_ms - elapsed_ms)
    flagged = COLOR_BLACK if updated_black_ms == 0 else None
    return ClockSnapshot(
        white_time_remaining_ms=max(0, white_remaining_ms),
        black_time_remaining_ms=updated_black_ms,
        flagged_color=flagged,
    )


def apply_increment(remaining_ms: int, increment_seconds: int) -> int:
    return max(0, remaining_ms) + (increment_seconds * MILLISECONDS_PER_SECOND)


def has_disconnect_expired(
    disconnected_at: datetime | None,
    current_time: datetime,
    timeout_seconds: int,
) -> bool:
    if disconnected_at is None:
        return False
    elapsed_seconds = (current_time - disconnected_at).total_seconds()
    return elapsed_seconds > timeout_seconds
