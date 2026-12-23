import chess
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.games.models import Game, Move
from config.constants import (
    AI_DIFFICULTY_ADVANCED,
    AI_DIFFICULTY_BEGINNER,
    AI_DIFFICULTY_INTERMEDIATE,
    AI_DIFFICULTY_MASTER,
    AI_GUEST_GAME_ID,
)

from .engine_client import EngineUnavailableError, MockChessEngineClient, StockfishEngineClient
from .models import AIGame

User = get_user_model()
VALID_PASSWORD = "StrongPassword123!"


class ChessEngineClientTests(TestCase):
    def test_mock_engine_returns_legal_moves_for_all_difficulties(self):
        client = MockChessEngineClient()
        self.assertTrue(client.is_available())
        board = chess.Board()
        for difficulty in (
            AI_DIFFICULTY_BEGINNER,
            AI_DIFFICULTY_INTERMEDIATE,
            AI_DIFFICULTY_ADVANCED,
            AI_DIFFICULTY_MASTER,
        ):
            chosen_uci = client.choose_best_move(board.fen(), difficulty)
            self.assertIn(chess.Move.from_uci(chosen_uci), board.legal_moves)

    def test_stockfish_client_reports_unavailable_when_missing(self):
        client = StockfishEngineClient(executable_path="/nonexistent/stockfish")
        self.assertFalse(client.is_available())
        with self.assertRaises(EngineUnavailableError):
            client.choose_best_move(chess.STARTING_FEN, AI_DIFFICULTY_BEGINNER)


class AIGameAPITests(APITestCase):
    def setUp(self):
        self.player = User.objects.create_user(
            username="ai_player",
            email="ai_player@example.com",
            password=VALID_PASSWORD,
            rating=1200,
        )
        self.other_player = User.objects.create_user(
            username="ai_outsider",
            email="ai_outsider@example.com",
            password=VALID_PASSWORD,
        )

    def test_registered_player_creates_plays_and_resigns_unrated_ai_game(self):
        self.client.force_authenticate(user=self.player)
        create_response = self.client.post(
            reverse("ai-games-create"),
            {
                "difficulty": AI_DIFFICULTY_MASTER,
                "player_color": "WHITE",
                "time_control": {"initial_seconds": 600, "increment_seconds": 0},
            },
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(create_response.data["saved"])
        self.assertFalse(create_response.data["is_rated"])
        game_id = create_response.data["game_id"]

        move_response = self.client.post(
            reverse("ai-games-move", kwargs={"game_id": game_id}),
            {"uci": "e2e4"},
            format="json",
        )
        self.assertEqual(move_response.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(move_response.data["last_ai_move_uci"])
        self.assertEqual(move_response.data["move_count"], 2)
        self.assertEqual(Move.objects.filter(game_id=game_id).count(), 2)

        self.client.force_authenticate(user=self.other_player)
        forbidden_response = self.client.get(reverse("ai-games-detail", kwargs={"game_id": game_id}))
        self.assertEqual(forbidden_response.status_code, status.HTTP_403_FORBIDDEN)

        self.client.force_authenticate(user=self.player)
        resign_response = self.client.post(reverse("ai-games-resign", kwargs={"game_id": game_id}))
        self.assertEqual(resign_response.status_code, status.HTTP_200_OK)
        self.assertEqual(resign_response.data["status"], Game.Status.COMPLETED)
        self.assertEqual(resign_response.data["result"], Game.Result.BLACK_WIN)

        self.player.refresh_from_db()
        self.assertEqual(self.player.rating, 1200)

    def test_registered_player_as_black_receives_ai_opening_move(self):
        self.client.force_authenticate(user=self.player)
        create_response = self.client.post(
            reverse("ai-games-create"),
            {"difficulty": AI_DIFFICULTY_INTERMEDIATE, "player_color": "BLACK"},
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(create_response.data["move_count"], 1)
        self.assertIsNotNone(create_response.data["last_ai_move_uci"])
        self.assertEqual(create_response.data["turn"], "BLACK")

    def test_guest_allowed_beginner_intermediate_without_saving_and_blocked_from_advanced(self):
        initial_game_count = Game.objects.count()
        initial_ai_count = AIGame.objects.count()

        forbidden_response = self.client.post(
            reverse("ai-games-create"),
            {"difficulty": AI_DIFFICULTY_ADVANCED, "player_color": "WHITE"},
            format="json",
        )
        self.assertEqual(forbidden_response.status_code, status.HTTP_403_FORBIDDEN)

        create_response = self.client.post(
            reverse("ai-games-create"),
            {"difficulty": AI_DIFFICULTY_BEGINNER, "player_color": "WHITE"},
            format="json",
        )
        self.assertEqual(create_response.status_code, status.HTTP_200_OK)
        self.assertEqual(create_response.data["game_id"], AI_GUEST_GAME_ID)
        self.assertTrue(create_response.data["is_guest"])
        self.assertFalse(create_response.data["saved"])

        move_response = self.client.post(
            reverse("ai-games-guest-move"),
            {
                "fen": create_response.data["current_fen"],
                "uci": "e2e4",
                "difficulty": AI_DIFFICULTY_INTERMEDIATE,
                "player_color": "WHITE",
                "move_history_uci": [],
            },
            format="json",
        )
        self.assertEqual(move_response.status_code, status.HTTP_200_OK)
        self.assertIsNotNone(move_response.data["last_ai_move_uci"])
        self.assertEqual(Game.objects.count(), initial_game_count)
        self.assertEqual(AIGame.objects.count(), initial_ai_count)
