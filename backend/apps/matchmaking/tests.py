from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.games.models import Game

from .models import MatchmakingQueueEntry
from .range_policy import calculate_rating_range, is_ai_fallback_available
from .services import MatchmakingService

User = get_user_model()
VALID_PASSWORD = "StrongPassword123!"


class MatchmakingRangePolicyTests(TestCase):
    def test_range_widens_every_30_seconds_up_to_400_and_offers_ai_at_90(self):
        self.assertEqual(calculate_rating_range(0), 200)
        self.assertEqual(calculate_rating_range(29), 200)
        self.assertEqual(calculate_rating_range(30), 300)
        self.assertEqual(calculate_rating_range(59), 300)
        self.assertEqual(calculate_rating_range(60), 400)
        self.assertEqual(calculate_rating_range(180), 400)

        self.assertFalse(is_ai_fallback_available(89))
        self.assertTrue(is_ai_fallback_available(90))


class MatchmakingServiceAndAPITests(APITestCase):
    def setUp(self):
        self.service = MatchmakingService()
        self.player_1200 = User.objects.create_user(
            username="mm_1200",
            email="mm_1200@example.com",
            password=VALID_PASSWORD,
            rating=1200,
        )
        self.player_1350 = User.objects.create_user(
            username="mm_1350",
            email="mm_1350@example.com",
            password=VALID_PASSWORD,
            rating=1350,
        )
        self.player_1550 = User.objects.create_user(
            username="mm_1550",
            email="mm_1550@example.com",
            password=VALID_PASSWORD,
            rating=1550,
        )
        self.player_1800 = User.objects.create_user(
            username="mm_1800",
            email="mm_1800@example.com",
            password=VALID_PASSWORD,
            rating=1800,
        )

    def test_rating_range_pairs_suitable_opponent_and_excludes_1800(self):
        base_time = timezone.now()
        first_result = self.service.join_queue(
            user=self.player_1200,
            initial_seconds=300,
            increment_seconds=0,
            current_time=base_time,
        )
        self.assertEqual(first_result["status"], MatchmakingQueueEntry.Status.WAITING)
        self.assertEqual(first_result["current_range"], 200)

        far_result = self.service.join_queue(
            user=self.player_1800,
            initial_seconds=300,
            increment_seconds=0,
            current_time=base_time + timedelta(seconds=1),
        )
        self.assertEqual(far_result["status"], MatchmakingQueueEntry.Status.WAITING)

        suitable_result = self.service.join_queue(
            user=self.player_1350,
            initial_seconds=300,
            increment_seconds=0,
            current_time=base_time + timedelta(seconds=2),
        )
        self.assertEqual(suitable_result["status"], MatchmakingQueueEntry.Status.MATCHED)
        matched_game = Game.objects.get(pk=suitable_result["game_id"])
        self.assertEqual(matched_game.mode, Game.Mode.ONLINE)
        self.assertTrue(matched_game.is_rated)
        self.assertEqual(matched_game.status, Game.Status.ACTIVE)
        self.assertEqual(
            {matched_game.white_player_id, matched_game.black_player_id},
            {self.player_1200.id, self.player_1350.id},
        )

    def test_widened_range_matches_350_gap_and_offers_ai_after_90s(self):
        base_time = timezone.now()
        self.service.join_queue(
            user=self.player_1200,
            initial_seconds=600,
            increment_seconds=0,
            current_time=base_time,
        )
        self.service.join_queue(
            user=self.player_1550,
            initial_seconds=600,
            increment_seconds=0,
            current_time=base_time,
        )

        too_early = self.service.get_queue_status(
            user=self.player_1200,
            current_time=base_time + timedelta(seconds=30),
        )
        self.assertEqual(too_early["status"], MatchmakingQueueEntry.Status.WAITING)
        self.assertEqual(too_early["current_range"], 300)
        self.assertFalse(too_early["ai_fallback_available"])

        widened_match = self.service.get_queue_status(
            user=self.player_1200,
            current_time=base_time + timedelta(seconds=60),
        )
        self.assertEqual(widened_match["status"], MatchmakingQueueEntry.Status.MATCHED)

        lonely_status = self.service.join_queue(
            user=self.player_1800,
            initial_seconds=180,
            increment_seconds=2,
            current_time=base_time,
        )
        self.assertEqual(lonely_status["status"], MatchmakingQueueEntry.Status.WAITING)
        fallback_status = self.service.get_queue_status(
            user=self.player_1800,
            current_time=base_time + timedelta(seconds=95),
        )
        self.assertTrue(fallback_status["ai_fallback_available"])

    def test_queue_api_prevents_duplicates_and_allows_cancel(self):
        queue_url = reverse("matchmaking-queue")
        self.client.force_authenticate(user=self.player_1200)

        join_response = self.client.post(
            queue_url,
            {"time_control": {"initial_seconds": 300, "increment_seconds": 3}},
            format="json",
        )
        self.assertEqual(join_response.status_code, status.HTTP_200_OK)
        self.assertEqual(join_response.data["status"], MatchmakingQueueEntry.Status.WAITING)

        duplicate_response = self.client.post(
            queue_url,
            {"time_control": {"initial_seconds": 300, "increment_seconds": 3}},
            format="json",
        )
        self.assertEqual(duplicate_response.status_code, status.HTTP_200_OK)
        self.assertEqual(
            MatchmakingQueueEntry.objects.filter(
                user=self.player_1200,
                status=MatchmakingQueueEntry.Status.WAITING,
            ).count(),
            1,
        )

        leave_response = self.client.delete(queue_url)
        self.assertEqual(leave_response.status_code, status.HTTP_200_OK)
        self.assertTrue(leave_response.data["removed"])
        self.assertEqual(
            MatchmakingQueueEntry.objects.filter(
                user=self.player_1200,
                status=MatchmakingQueueEntry.Status.WAITING,
            ).count(),
            0,
        )
