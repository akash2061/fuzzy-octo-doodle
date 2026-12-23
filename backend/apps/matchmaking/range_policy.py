from datetime import datetime

from config.constants import (
    MATCHMAKING_AI_FALLBACK_SECONDS,
    MATCHMAKING_INITIAL_RANGE,
    MATCHMAKING_MAX_RANGE,
    MATCHMAKING_WIDEN_INTERVAL_SECONDS,
    MATCHMAKING_WIDEN_STEP,
)


def calculate_wait_seconds(enqueued_at: datetime, current_time: datetime) -> int:
    delta = (current_time - enqueued_at).total_seconds()
    return max(0, int(delta))


def calculate_rating_range(wait_seconds: int) -> int:
    widening_steps = max(0, wait_seconds) // MATCHMAKING_WIDEN_INTERVAL_SECONDS
    expanded_range = MATCHMAKING_INITIAL_RANGE + (widening_steps * MATCHMAKING_WIDEN_STEP)
    return min(expanded_range, MATCHMAKING_MAX_RANGE)


def are_ratings_compatible(
    *,
    first_rating: int,
    first_range: int,
    second_rating: int,
    second_range: int,
) -> bool:
    rating_difference = abs(first_rating - second_rating)
    return rating_difference <= first_range and rating_difference <= second_range


def is_ai_fallback_available(wait_seconds: int) -> bool:
    return wait_seconds >= MATCHMAKING_AI_FALLBACK_SECONDS
