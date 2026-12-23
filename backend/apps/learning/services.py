from datetime import date

import chess
from django.utils import timezone
from rest_framework.exceptions import NotFound

from apps.games.engine import ChessRulesEngine
from config.constants import PUZZLE_HISTORY_LIMIT

from .models import Puzzle, PuzzleAttempt
from .seed_puzzles import SEED_PUZZLES


def ensure_seed_puzzles_exist() -> None:
    if Puzzle.objects.exists():
        return
    for puzzle_data in SEED_PUZZLES:
        Puzzle.objects.get_or_create(
            title=puzzle_data["title"],
            defaults=puzzle_data,
        )


def _serialize_puzzle_public(puzzle: Puzzle, solved_by_me: bool, display_date: date) -> dict:
    board = chess.Board(puzzle.fen)
    turn_color = "WHITE" if board.turn == chess.WHITE else "BLACK"
    return {
        "id": puzzle.id,
        "title": puzzle.title,
        "fen": puzzle.fen,
        "turn": turn_color,
        "difficulty": puzzle.difficulty,
        "theme": puzzle.theme,
        "hint": puzzle.hint,
        "required_move_count": len(puzzle.solution_uci),
        "legal_moves": [move.uci() for move in board.legal_moves],
        "puzzle_date": display_date.isoformat(),
        "solved_by_me": solved_by_me,
    }


class PuzzleService:
    def __init__(self):
        self.chess_engine = ChessRulesEngine()

    def get_daily_puzzle(self, user=None, target_date: date | None = None) -> dict:
        ensure_seed_puzzles_exist()
        today = target_date or timezone.now().date()
        puzzle = Puzzle.objects.filter(puzzle_date=today).first()
        if puzzle is None:
            all_puzzles = list(Puzzle.objects.order_by("id"))
            puzzle = all_puzzles[today.toordinal() % len(all_puzzles)]

        solved_by_me = False
        if user and user.is_authenticated:
            solved_by_me = PuzzleAttempt.objects.filter(
                puzzle=puzzle,
                player=user,
                is_correct=True,
            ).exists()

        return _serialize_puzzle_public(puzzle, solved_by_me=solved_by_me, display_date=today)

    def submit_attempt(
        self,
        *,
        puzzle_id: int,
        submitted_moves: list[str],
        user=None,
    ) -> dict:
        try:
            puzzle = Puzzle.objects.get(pk=puzzle_id)
        except Puzzle.DoesNotExist:
            raise NotFound("Puzzle not found.")

        normalized_moves = [move.strip().lower() for move in submitted_moves if move.strip()]
        expected_solution = [move.strip().lower() for move in puzzle.solution_uci]

        board = chess.Board(puzzle.fen)
        for uci_move in normalized_moves:
            try:
                parsed_move = chess.Move.from_uci(uci_move)
            except ValueError:
                return {
                    "puzzle_id": puzzle.id,
                    "correct": False,
                    "saved": False,
                    "message": "Invalid move format. Use UCI notation such as e1e8.",
                    "hint": puzzle.hint,
                }
            if parsed_move not in board.legal_moves:
                return {
                    "puzzle_id": puzzle.id,
                    "correct": False,
                    "saved": False,
                    "message": "That move is not legal in this puzzle position.",
                    "hint": puzzle.hint,
                }
            board.push(parsed_move)

        is_correct = normalized_moves == expected_solution
        is_saved = False
        if user and user.is_authenticated:
            PuzzleAttempt.objects.create(
                puzzle=puzzle,
                player=user,
                submitted_moves=normalized_moves,
                is_correct=is_correct,
            )
            is_saved = True

        response_payload = {
            "puzzle_id": puzzle.id,
            "correct": is_correct,
            "saved": is_saved,
            "message": (
                "Correct! Well played."
                if is_correct
                else "Not the best move — try again!"
            ),
            "hint": puzzle.hint,
        }
        if is_correct:
            response_payload["solution"] = expected_solution
        return response_payload

    def get_user_puzzle_history(self, user) -> dict:
        attempts = list(
            PuzzleAttempt.objects.filter(player=user)
            .select_related("puzzle")
            .order_by("-attempted_at")[:PUZZLE_HISTORY_LIMIT]
        )
        solved_count = (
            PuzzleAttempt.objects.filter(player=user, is_correct=True)
            .values("puzzle_id")
            .distinct()
            .count()
        )
        return {
            "solved_count": solved_count,
            "attempts": [
                {
                    "id": attempt.id,
                    "puzzle_id": attempt.puzzle_id,
                    "puzzle_title": attempt.puzzle.title,
                    "difficulty": attempt.puzzle.difficulty,
                    "theme": attempt.puzzle.theme,
                    "submitted_moves": attempt.submitted_moves,
                    "is_correct": attempt.is_correct,
                    "attempted_at": attempt.attempted_at.isoformat(),
                }
                for attempt in attempts
            ],
        }
