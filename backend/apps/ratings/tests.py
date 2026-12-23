from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.games.models import Game
from apps.games.services import GameService

from .calculator import StandardEloCalculator
from .models import RatingHistory
from .services import RatingService

User = get_user_model()
VALID_PASSWORD = "StrongPassword123!"


class StandardEloCalculatorTests(TestCase):
    def setUp(self):
        self.calculator = StandardEloCalculator()

    def test_equal_1200_players_win_produces_1216_and_1184(self):
        update = self.calculator.calculate_pair(1200, 1200, 1.0)
        self.assertEqual(update.white_new_rating, 1216)
        self.assertEqual(update.white_delta, 16)
        self.assertEqual(update.black_new_rating, 1184)
        self.assertEqual(update.black_delta, -16)

    def test_equal_players_draw_leaves_ratings_unchanged(self):
        update = self.calculator.calculate_pair(1200, 1200, 0.5)
        self.assertEqual(update.white_new_rating, 1200)
        self.assertEqual(update.black_new_rating, 1200)


class RatingServiceAndAPITests(APITestCase):
    def setUp(self):
        self.game_service = GameService()
        self.rating_service = RatingService()
        self.alice = User.objects.create_user(
            username="alice_elo",
            email="alice_elo@example.com",
            password=VALID_PASSWORD,
            rating=1200,
        )
        self.bob = User.objects.create_user(
            username="bob_elo",
            email="bob_elo@example.com",
            password=VALID_PASSWORD,
            rating=1200,
        )
        self.suspended_player = User.objects.create_user(
            username="suspended_elo",
            email="suspended_elo@example.com",
            password=VALID_PASSWORD,
            rating=2400,
            status=User.Status.SUSPENDED,
        )

    def _create_active_rated_game(self, started_at):
        return Game.objects.create(
            white_player=self.alice,
            black_player=self.bob,
            mode=Game.Mode.ONLINE,
            is_rated=True,
            status=Game.Status.ACTIVE,
            time_control_category=Game.TimeControlCategory.RAPID,
            initial_seconds=600,
            increment_seconds=0,
            white_time_remaining_ms=600000,
            black_time_remaining_ms=600000,
            started_at=started_at,
            turn_started_at=started_at,
        )

    def test_rated_game_updates_elo_once_and_private_game_is_unrated(self):
        base_time = timezone.now()
        rated_game = self._create_active_rated_game(base_time)
        completed_game = self.game_service.resign_game(
            game_id=rated_game.id,
            user=self.bob,
            current_time=base_time + timedelta(seconds=5),
        )
        self.assertTrue(completed_game.ratings_applied)
        self.alice.refresh_from_db()
        self.bob.refresh_from_db()
        self.assertEqual(self.alice.rating, 1216)
        self.assertEqual(self.bob.rating, 1184)
        self.assertEqual(RatingHistory.objects.filter(game=completed_game).count(), 2)

        applied_again = self.rating_service.apply_game_result(completed_game)
        self.assertFalse(applied_again)
        self.alice.refresh_from_db()
        self.assertEqual(self.alice.rating, 1216)

        private_game = self.game_service.create_game(creator=self.alice, game_mode=Game.Mode.PRIVATE)
        private_game = self.game_service.join_game_by_code(
            joining_user=self.bob,
            room_code=private_game.room_code,
            current_time=base_time,
        )
        self.game_service.resign_game(
            game_id=private_game.id,
            user=self.alice,
            current_time=base_time + timedelta(seconds=5),
        )
        self.alice.refresh_from_db()
        self.bob.refresh_from_db()
        self.assertEqual(self.alice.rating, 1216)
        self.assertEqual(self.bob.rating, 1184)

    def test_abandoned_rated_game_updates_ratings(self):
        base_time = timezone.now()
        rated_game = self._create_active_rated_game(base_time)
        self.game_service.mark_player_disconnected(
            game_id=rated_game.id,
            user_id=self.alice.id,
            disconnected_at=base_time,
        )
        forfeited_game, did_end = self.game_service.check_game_timeouts(
            rated_game.id,
            current_time=base_time + timedelta(seconds=61),
        )
        self.assertTrue(did_end)
        self.assertEqual(forfeited_game.termination, Game.Termination.ABANDONMENT)
        self.alice.refresh_from_db()
        self.bob.refresh_from_db()
        self.assertEqual(self.alice.rating, 1184)
        self.assertEqual(self.bob.rating, 1216)

    def test_leaderboard_excludes_suspended_and_statistics_endpoint(self):
        base_time = timezone.now()
        rated_game = self._create_active_rated_game(base_time)
        self.game_service.resign_game(
            game_id=rated_game.id,
            user=self.bob,
            current_time=base_time + timedelta(seconds=10),
        )

        global_response = self.client.get(f"{reverse('leaderboard')}?period=global")
        self.assertEqual(global_response.status_code, status.HTTP_200_OK)
        usernames = [entry["username"] for entry in global_response.data["entries"]]
        self.assertEqual(usernames, ["alice_elo", "bob_elo"])
        self.assertNotIn("suspended_elo", usernames)

        weekly_response = self.client.get(f"{reverse('leaderboard')}?period=weekly")
        self.assertEqual(weekly_response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(weekly_response.data["entries"]), 2)

        self.alice.refresh_from_db()
        self.client.force_authenticate(user=self.alice)
        stats_response = self.client.get(reverse("users-me-statistics"))
        self.assertEqual(stats_response.status_code, status.HTTP_200_OK)
        self.assertEqual(stats_response.data["current_rating"], 1216)
        self.assertEqual(stats_response.data["wins"], 1)
        self.assertEqual(len(stats_response.data["recent_history"]), 1)

        rating_response = self.client.get(reverse("player-rating", kwargs={"player_id": self.alice.id}))
        self.assertEqual(rating_response.status_code, status.HTTP_200_OK)
        self.assertEqual(rating_response.data["rating"], 1216)
