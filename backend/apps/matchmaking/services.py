import secrets
from datetime import datetime

from django.contrib.auth import get_user_model
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.games.clocks import classify_time_control
from apps.games.engine import ChessRulesEngine
from apps.games.models import Game
from apps.games.services import GameService
from config.constants import (
    DEFAULT_INCREMENT_SECONDS,
    DEFAULT_INITIAL_SECONDS,
    MILLISECONDS_PER_SECOND,
    QUEUE_STATUS_IDLE,
)

User = get_user_model()

from .models import MatchmakingQueueEntry
from .range_policy import (
    are_ratings_compatible,
    calculate_rating_range,
    calculate_wait_seconds,
    is_ai_fallback_available,
)


class MatchmakingService:
    def __init__(self, game_service: GameService | None = None):
        self.game_service = game_service or GameService()
        self.chess_engine = ChessRulesEngine()

    def _serialize_waiting_entry(
        self,
        entry: MatchmakingQueueEntry,
        current_time: datetime,
    ) -> dict:
        wait_seconds = calculate_wait_seconds(entry.enqueued_at, current_time)
        current_range = calculate_rating_range(wait_seconds)
        return {
            "status": MatchmakingQueueEntry.Status.WAITING,
            "entry_id": entry.id,
            "rating": entry.rating_snapshot,
            "time_control_category": entry.time_control_category,
            "initial_seconds": entry.initial_seconds,
            "increment_seconds": entry.increment_seconds,
            "elapsed_seconds": wait_seconds,
            "current_range": current_range,
            "ai_fallback_available": is_ai_fallback_available(wait_seconds),
            "enqueued_at": entry.enqueued_at.isoformat(),
        }

    def _serialize_matched_entry(self, entry: MatchmakingQueueEntry, current_time: datetime) -> dict:
        game = self.game_service.get_game_by_id(entry.matched_game_id)
        return {
            "status": MatchmakingQueueEntry.Status.MATCHED,
            "entry_id": entry.id,
            "game_id": str(game.id),
            "game": self.game_service.build_game_state_payload(game, current_time=current_time),
        }

    def _find_compatible_opponent_entry(
        self,
        entry: MatchmakingQueueEntry,
        current_time: datetime,
    ) -> MatchmakingQueueEntry | None:
        my_wait_seconds = calculate_wait_seconds(entry.enqueued_at, current_time)
        my_range = calculate_rating_range(my_wait_seconds)

        candidates = (
            MatchmakingQueueEntry.objects.filter(
                status=MatchmakingQueueEntry.Status.WAITING,
                initial_seconds=entry.initial_seconds,
                increment_seconds=entry.increment_seconds,
                user__status=User.Status.ACTIVE,
                user__is_active=True,
            )
            .exclude(user_id=entry.user_id)
            .select_related("user")
            .order_by("enqueued_at", "id")
        )

        best_candidate = None
        best_difference = None

        for candidate in candidates:
            candidate_wait = calculate_wait_seconds(candidate.enqueued_at, current_time)
            candidate_range = calculate_rating_range(candidate_wait)
            if not are_ratings_compatible(
                first_rating=entry.rating_snapshot,
                first_range=my_range,
                second_rating=candidate.rating_snapshot,
                second_range=candidate_range,
            ):
                continue

            difference = abs(entry.rating_snapshot - candidate.rating_snapshot)
            if best_difference is None or difference < best_difference:
                best_difference = difference
                best_candidate = candidate

        return best_candidate

    def _pair_entries_atomically(
        self,
        first_entry: MatchmakingQueueEntry,
        second_entry: MatchmakingQueueEntry,
        current_time: datetime,
    ) -> Game | None:
        initial_ms = first_entry.initial_seconds * MILLISECONDS_PER_SECOND
        assign_first_as_white = secrets.choice((True, False))
        white_player_id = first_entry.user_id if assign_first_as_white else second_entry.user_id
        black_player_id = second_entry.user_id if assign_first_as_white else first_entry.user_id

        with transaction.atomic():
            first_claimed = MatchmakingQueueEntry.objects.filter(
                pk=first_entry.pk,
                status=MatchmakingQueueEntry.Status.WAITING,
            ).update(
                status=MatchmakingQueueEntry.Status.MATCHED,
                matched_at=current_time,
            )
            if first_claimed != 1:
                return None

            second_claimed = MatchmakingQueueEntry.objects.filter(
                pk=second_entry.pk,
                status=MatchmakingQueueEntry.Status.WAITING,
            ).update(
                status=MatchmakingQueueEntry.Status.MATCHED,
                matched_at=current_time,
            )
            if second_claimed != 1:
                raise IntegrityError("Opponent queue entry was already matched.")

            matched_game = Game.objects.create(
                white_player_id=white_player_id,
                black_player_id=black_player_id,
                mode=Game.Mode.ONLINE,
                is_rated=True,
                status=Game.Status.ACTIVE,
                result=Game.Result.ONGOING,
                termination=Game.Termination.NONE,
                time_control_category=first_entry.time_control_category,
                initial_seconds=first_entry.initial_seconds,
                increment_seconds=first_entry.increment_seconds,
                white_time_remaining_ms=initial_ms,
                black_time_remaining_ms=initial_ms,
                current_fen=self.chess_engine.starting_fen(),
                started_at=current_time,
                turn_started_at=current_time,
            )

            MatchmakingQueueEntry.objects.filter(
                pk__in=(first_entry.pk, second_entry.pk),
            ).update(matched_game=matched_game)

        return matched_game

    def _attempt_match(self, entry: MatchmakingQueueEntry, current_time: datetime) -> dict:
        candidate = self._find_compatible_opponent_entry(entry, current_time)
        if candidate is not None:
            try:
                matched_game = self._pair_entries_atomically(entry, candidate, current_time)
                if matched_game is not None:
                    entry.refresh_from_db()
                    return self._serialize_matched_entry(entry, current_time)
            except IntegrityError:
                pass

        entry.refresh_from_db()
        if entry.status == MatchmakingQueueEntry.Status.MATCHED and entry.matched_game_id:
            return self._serialize_matched_entry(entry, current_time)
        return self._serialize_waiting_entry(entry, current_time)

    def join_queue(
        self,
        *,
        user,
        initial_seconds: int = DEFAULT_INITIAL_SECONDS,
        increment_seconds: int = DEFAULT_INCREMENT_SECONDS,
        current_time: datetime | None = None,
    ) -> dict:
        now = current_time or timezone.now()
        existing_waiting = MatchmakingQueueEntry.objects.filter(
            user=user,
            status=MatchmakingQueueEntry.Status.WAITING,
        ).first()
        if existing_waiting is not None:
            return self._attempt_match(existing_waiting, now)

        category = classify_time_control(initial_seconds, increment_seconds)
        try:
            entry = MatchmakingQueueEntry.objects.create(
                user=user,
                rating_snapshot=user.rating,
                initial_seconds=initial_seconds,
                increment_seconds=increment_seconds,
                time_control_category=category,
                status=MatchmakingQueueEntry.Status.WAITING,
                enqueued_at=now,
            )
        except IntegrityError:
            entry = MatchmakingQueueEntry.objects.get(
                user=user,
                status=MatchmakingQueueEntry.Status.WAITING,
            )

        return self._attempt_match(entry, now)

    def get_queue_status(self, *, user, current_time: datetime | None = None) -> dict:
        now = current_time or timezone.now()
        waiting_entry = MatchmakingQueueEntry.objects.filter(
            user=user,
            status=MatchmakingQueueEntry.Status.WAITING,
        ).first()
        if waiting_entry is not None:
            return self._attempt_match(waiting_entry, now)

        recent_matched = (
            MatchmakingQueueEntry.objects.filter(
                user=user,
                status=MatchmakingQueueEntry.Status.MATCHED,
                matched_game__status=Game.Status.ACTIVE,
            )
            .order_by("-matched_at")
            .first()
        )
        if recent_matched is not None:
            return self._serialize_matched_entry(recent_matched, now)

        return {"status": QUEUE_STATUS_IDLE}

    def leave_queue(self, *, user) -> bool:
        updated_count = MatchmakingQueueEntry.objects.filter(
            user=user,
            status=MatchmakingQueueEntry.Status.WAITING,
        ).update(status=MatchmakingQueueEntry.Status.CANCELLED)
        return updated_count > 0
