from datetime import timedelta

from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Count, Max, Min, Q, Sum
from django.utils import timezone
from rest_framework.exceptions import NotFound

from apps.games.models import Game
from config.constants import (
    LEADERBOARD_DEFAULT_LIMIT,
    LEADERBOARD_MONTHLY_DAYS,
    LEADERBOARD_PERIOD_GLOBAL,
    LEADERBOARD_PERIOD_MONTHLY,
    LEADERBOARD_PERIOD_WEEKLY,
    LEADERBOARD_WEEKLY_DAYS,
    PERCENTAGE_SCALE,
    PUBLIC_RATING_HISTORY_LIMIT,
    RECENT_RATING_HISTORY_LIMIT,
)

from .calculator import IRatingCalculator, StandardEloCalculator, actual_scores_for_result
from .models import RatingHistory

User = get_user_model()


def _serialize_history_entry(entry: RatingHistory) -> dict:
    return {
        "game_id": str(entry.game_id),
        "opponent_id": entry.opponent_id,
        "opponent_username": entry.opponent.username if entry.opponent else "Unknown",
        "old_rating": entry.old_rating,
        "new_rating": entry.new_rating,
        "rating_delta": entry.rating_delta,
        "outcome": entry.outcome,
        "created_at": entry.created_at.isoformat(),
    }


def _count_record_for_user(user_id: int, since_time=None) -> dict:
    queryset = RatingHistory.objects.filter(player_id=user_id)
    if since_time is not None:
        queryset = queryset.filter(created_at__gte=since_time)
    aggregated = queryset.aggregate(
        total=Count("id"),
        wins=Count("id", filter=Q(outcome=RatingHistory.Outcome.WIN)),
        losses=Count("id", filter=Q(outcome=RatingHistory.Outcome.LOSS)),
        draws=Count("id", filter=Q(outcome=RatingHistory.Outcome.DRAW)),
        period_delta=Sum("rating_delta"),
    )
    return {
        "total_games": aggregated["total"] or 0,
        "wins": aggregated["wins"] or 0,
        "losses": aggregated["losses"] or 0,
        "draws": aggregated["draws"] or 0,
        "period_delta": aggregated["period_delta"] or 0,
    }


class RatingService:
    def __init__(self, calculator: IRatingCalculator | None = None):
        self.calculator = calculator or StandardEloCalculator()

    @transaction.atomic
    def apply_game_result(self, game: Game) -> bool:
        if (
            not game.is_rated
            or game.ratings_applied
            or game.status != Game.Status.COMPLETED
            or game.result == Game.Result.ONGOING
            or game.white_player_id is None
            or game.black_player_id is None
        ):
            return False

        claimed_rows = Game.objects.filter(
            pk=game.pk,
            is_rated=True,
            ratings_applied=False,
            status=Game.Status.COMPLETED,
        ).update(ratings_applied=True)

        if claimed_rows != 1:
            return False

        white_player = User.objects.get(pk=game.white_player_id)
        black_player = User.objects.get(pk=game.black_player_id)

        white_score, white_outcome, black_outcome = actual_scores_for_result(game.result)
        elo_update = self.calculator.calculate_pair(
            white_player.rating,
            black_player.rating,
            white_score,
        )

        white_player.rating = elo_update.white_new_rating
        black_player.rating = elo_update.black_new_rating
        white_player.save(update_fields=["rating", "updated_at"])
        black_player.save(update_fields=["rating", "updated_at"])

        RatingHistory.objects.create(
            game=game,
            player=white_player,
            opponent=black_player,
            old_rating=elo_update.white_old_rating,
            new_rating=elo_update.white_new_rating,
            rating_delta=elo_update.white_delta,
            outcome=white_outcome,
        )
        RatingHistory.objects.create(
            game=game,
            player=black_player,
            opponent=white_player,
            old_rating=elo_update.black_old_rating,
            new_rating=elo_update.black_new_rating,
            rating_delta=elo_update.black_delta,
            outcome=black_outcome,
        )
        return True

    def get_player_statistics(self, user) -> dict:
        completed_games = Game.objects.filter(
            Q(white_player=user) | Q(black_player=user),
            status=Game.Status.COMPLETED,
        )
        total_games = completed_games.count()
        wins = completed_games.filter(winner=user).count()
        draws = completed_games.filter(result=Game.Result.DRAW).count()
        losses = total_games - wins - draws
        win_rate = round((wins / total_games) * PERCENTAGE_SCALE, 1) if total_games > 0 else 0.0

        history_queryset = RatingHistory.objects.filter(player=user).select_related("opponent")
        bounds = history_queryset.aggregate(
            peak_rating=Max("new_rating"),
            lowest_rating=Min("new_rating"),
        )
        recent_entries = [
            _serialize_history_entry(entry)
            for entry in history_queryset[:RECENT_RATING_HISTORY_LIMIT]
        ]

        return {
            "user_id": user.id,
            "username": user.username,
            "current_rating": user.rating,
            "peak_rating": max(user.rating, bounds["peak_rating"] or user.rating),
            "lowest_rating": min(user.rating, bounds["lowest_rating"] or user.rating),
            "total_games": total_games,
            "wins": wins,
            "losses": losses,
            "draws": draws,
            "win_rate": win_rate,
            "recent_history": recent_entries,
        }

    def get_player_rating(self, player_id: int) -> dict:
        try:
            player = User.objects.get(pk=player_id, status=User.Status.ACTIVE, is_active=True)
        except User.DoesNotExist:
            raise NotFound("Player not found.")

        rated_stats = _count_record_for_user(player.id)
        recent_entries = [
            _serialize_history_entry(entry)
            for entry in RatingHistory.objects.filter(player=player).select_related("opponent")[
                :PUBLIC_RATING_HISTORY_LIMIT
            ]
        ]
        return {
            "player_id": player.id,
            "username": player.username,
            "rating": player.rating,
            "country": player.country,
            "total_rated_games": rated_stats["total_games"],
            "wins": rated_stats["wins"],
            "losses": rated_stats["losses"],
            "draws": rated_stats["draws"],
            "recent_history": recent_entries,
        }

    def get_leaderboard(
        self,
        period: str = LEADERBOARD_PERIOD_GLOBAL,
        limit: int = LEADERBOARD_DEFAULT_LIMIT,
        current_time=None,
    ) -> dict:
        now = current_time or timezone.now()
        normalized_period = (period or LEADERBOARD_PERIOD_GLOBAL).strip().lower()

        since_time = None
        if normalized_period == LEADERBOARD_PERIOD_WEEKLY:
            since_time = now - timedelta(days=LEADERBOARD_WEEKLY_DAYS)
        elif normalized_period == LEADERBOARD_PERIOD_MONTHLY:
            since_time = now - timedelta(days=LEADERBOARD_MONTHLY_DAYS)
        else:
            normalized_period = LEADERBOARD_PERIOD_GLOBAL

        eligible_users = User.objects.filter(status=User.Status.ACTIVE, is_active=True)
        if since_time is not None:
            eligible_user_ids = (
                RatingHistory.objects.filter(created_at__gte=since_time)
                .values_list("player_id", flat=True)
                .distinct()
            )
            eligible_users = eligible_users.filter(id__in=eligible_user_ids)

        entries = []
        for player in eligible_users:
            stats = _count_record_for_user(player.id, since_time=since_time)
            entries.append(
                {
                    "player_id": player.id,
                    "username": player.username,
                    "rating": player.rating,
                    "country": player.country,
                    "wins": stats["wins"],
                    "losses": stats["losses"],
                    "draws": stats["draws"],
                    "total_games": stats["total_games"],
                    "period_delta": stats["period_delta"],
                }
            )

        entries.sort(key=lambda entry: (-entry["rating"], -entry["wins"], entry["player_id"]))
        ranked_entries = [
            {"rank": index + 1, **entry}
            for index, entry in enumerate(entries[:limit])
        ]

        return {
            "period": normalized_period,
            "generated_at": now.isoformat(),
            "entries": ranked_entries,
        }
