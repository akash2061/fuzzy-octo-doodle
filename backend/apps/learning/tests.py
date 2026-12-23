import chess
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from .models import Puzzle, PuzzleAttempt
from .seed_puzzles import SEED_PUZZLES

User = get_user_model()
VALID_PASSWORD = "StrongPassword123!"


class SeedPuzzlesValidationTests(TestCase):
    def test_all_seed_puzzles_are_legal_and_deliver_checkmate(self):
        for puzzle_data in SEED_PUZZLES:
            board = chess.Board(puzzle_data["fen"])
            for uci_move in puzzle_data["solution_uci"]:
                parsed_move = chess.Move.from_uci(uci_move)
                self.assertIn(parsed_move, board.legal_moves, msg=puzzle_data["title"])
                board.push(parsed_move)
            self.assertTrue(board.is_checkmate(), msg=f"Expected checkmate: {puzzle_data['title']}")


class DailyPuzzleAPITests(APITestCase):
    def setUp(self):
        self.player = User.objects.create_user(
            username="puzzle_solver",
            email="puzzle@example.com",
            password=VALID_PASSWORD,
        )

    def test_daily_puzzle_hides_solution_and_validates_registered_and_guest_attempts(self):
        daily_response = self.client.get(reverse("puzzles-daily"))
        self.assertEqual(daily_response.status_code, status.HTTP_200_OK)
        self.assertNotIn("solution", daily_response.data)
        self.assertNotIn("solution_uci", daily_response.data)
        puzzle_id = daily_response.data["id"]
        puzzle = Puzzle.objects.get(pk=puzzle_id)
        correct_move = puzzle.solution_uci[0]
        wrong_move = next(
            move for move in daily_response.data["legal_moves"] if move != correct_move
        )

        guest_attempt = self.client.post(
            reverse("puzzles-attempt", kwargs={"puzzle_id": puzzle_id}),
            {"uci": correct_move},
            format="json",
        )
        self.assertEqual(guest_attempt.status_code, status.HTTP_200_OK)
        self.assertTrue(guest_attempt.data["correct"])
        self.assertFalse(guest_attempt.data["saved"])
        self.assertEqual(PuzzleAttempt.objects.count(), 0)

        self.client.force_authenticate(user=self.player)
        wrong_attempt = self.client.post(
            reverse("puzzles-attempt", kwargs={"puzzle_id": puzzle_id}),
            {"uci": wrong_move},
            format="json",
        )
        self.assertEqual(wrong_attempt.status_code, status.HTTP_200_OK)
        self.assertFalse(wrong_attempt.data["correct"])
        self.assertNotIn("solution", wrong_attempt.data)
        self.assertTrue(wrong_attempt.data["saved"])

        correct_attempt = self.client.post(
            reverse("puzzles-attempt", kwargs={"puzzle_id": puzzle_id}),
            {"uci": correct_move},
            format="json",
        )
        self.assertEqual(correct_attempt.status_code, status.HTTP_200_OK)
        self.assertTrue(correct_attempt.data["correct"])
        self.assertEqual(correct_attempt.data["solution"], [correct_move])

        history_response = self.client.get(reverse("puzzles-history"))
        self.assertEqual(history_response.status_code, status.HTTP_200_OK)
        self.assertEqual(history_response.data["solved_count"], 1)
        self.assertEqual(len(history_response.data["attempts"]), 2)
