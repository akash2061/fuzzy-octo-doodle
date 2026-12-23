import os
from abc import ABC, abstractmethod

import chess
import chess.engine
from django.conf import settings

from config.constants import (
    AI_DIFFICULTY_ADVANCED,
    AI_DIFFICULTY_BEGINNER,
    AI_DIFFICULTY_INTERMEDIATE,
    AI_DIFFICULTY_MASTER,
    AI_DIFFICULTY_SETTINGS,
    AI_ENGINE_MOCK,
    AI_ENGINE_STOCKFISH,
)

DIFFICULTY_CONFIG_MAP = {item["key"]: item for item in AI_DIFFICULTY_SETTINGS}

PIECE_VALUES = {
    chess.PAWN: 100,
    chess.KNIGHT: 320,
    chess.BISHOP: 330,
    chess.ROOK: 500,
    chess.QUEEN: 900,
    chess.KING: 20000,
}

CENTER_SQUARES = (chess.E4, chess.D4, chess.E5, chess.D5)
CHECK_BONUS_SCORE = 35
CENTER_CONTROL_BONUS = 18
CHECKMATE_SCORE = 100000


class EngineUnavailableError(Exception):
    pass


class IChessEngineClient(ABC):
    @property
    @abstractmethod
    def engine_name(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def is_available(self) -> bool:
        raise NotImplementedError

    @abstractmethod
    def choose_best_move(self, fen: str, difficulty: str) -> str:
        raise NotImplementedError


def _evaluate_material_and_center(board: chess.Board, perspective_color: bool) -> int:
    if board.is_checkmate():
        return -CHECKMATE_SCORE if board.turn == perspective_color else CHECKMATE_SCORE
    if board.is_stalemate() or board.is_insufficient_material():
        return 0

    score = 0
    for square, piece in board.piece_map().items():
        piece_score = PIECE_VALUES[piece.piece_type]
        if square in CENTER_SQUARES:
            piece_score += CENTER_CONTROL_BONUS
        if piece.color == perspective_color:
            score += piece_score
        else:
            score -= piece_score

    if board.is_check():
        score += -CHECK_BONUS_SCORE if board.turn == perspective_color else CHECK_BONUS_SCORE
    return score


class StockfishEngineClient(IChessEngineClient):
    def __init__(self, executable_path: str | None = None):
        self.executable_path = (
            executable_path
            if executable_path is not None
            else getattr(settings, "STOCKFISH_PATH", "").strip()
        )

    @property
    def engine_name(self) -> str:
        return AI_ENGINE_STOCKFISH

    def is_available(self) -> bool:
        return bool(
            self.executable_path
            and os.path.isfile(self.executable_path)
            and os.access(self.executable_path, os.X_OK)
        )

    def choose_best_move(self, fen: str, difficulty: str) -> str:
        if not self.is_available():
            raise EngineUnavailableError("Stockfish executable is not configured or accessible.")

        config = DIFFICULTY_CONFIG_MAP.get(
            difficulty,
            DIFFICULTY_CONFIG_MAP[AI_DIFFICULTY_INTERMEDIATE],
        )
        board = chess.Board(fen)
        if not any(board.legal_moves):
            raise EngineUnavailableError("No legal moves available for the current position.")

        try:
            with chess.engine.SimpleEngine.popen_uci(self.executable_path) as engine:
                engine.configure({"Skill Level": config["skill_level"]})
                limit = chess.engine.Limit(
                    time=config["time_limit_seconds"],
                    depth=config["depth"],
                )
                result = engine.play(board, limit)
                if result.move is None or result.move not in board.legal_moves:
                    raise EngineUnavailableError("Stockfish returned an illegal or empty move.")
                return result.move.uci()
        except (chess.engine.EngineError, chess.engine.EngineTerminatedError, OSError, TimeoutError) as error:
            raise EngineUnavailableError(f"Stockfish engine failure: {error}")


class MockChessEngineClient(IChessEngineClient):
    @property
    def engine_name(self) -> str:
        return AI_ENGINE_MOCK

    def is_available(self) -> bool:
        return True

    def _score_one_ply(self, board: chess.Board, move: chess.Move, perspective_color: bool) -> int:
        board.push(move)
        score = _evaluate_material_and_center(board, perspective_color)
        board.pop()
        return score

    def _score_two_ply(self, board: chess.Board, move: chess.Move, perspective_color: bool) -> int:
        board.push(move)
        if board.is_checkmate():
            board.pop()
            return CHECKMATE_SCORE
        if board.is_stalemate() or board.is_insufficient_material():
            board.pop()
            return 0

        opponent_moves = list(board.legal_moves)
        worst_reply_score = CHECKMATE_SCORE
        for opponent_move in opponent_moves[:20]:
            board.push(opponent_move)
            reply_score = _evaluate_material_and_center(board, perspective_color)
            board.pop()
            if reply_score < worst_reply_score:
                worst_reply_score = reply_score
        board.pop()
        return worst_reply_score

    def choose_best_move(self, fen: str, difficulty: str) -> str:
        board = chess.Board(fen)
        legal_moves = sorted(board.legal_moves, key=lambda candidate: candidate.uci())
        if not legal_moves:
            raise EngineUnavailableError("No legal moves available for the current position.")

        if difficulty == AI_DIFFICULTY_BEGINNER:
            return legal_moves[0].uci()

        perspective_color = board.turn
        if difficulty in (AI_DIFFICULTY_ADVANCED, AI_DIFFICULTY_MASTER):
            scored_moves = sorted(
                legal_moves,
                key=lambda candidate: (
                    -self._score_two_ply(board, candidate, perspective_color),
                    candidate.uci(),
                ),
            )
            return scored_moves[0].uci()

        scored_moves = sorted(
            legal_moves,
            key=lambda candidate: (
                -self._score_one_ply(board, candidate, perspective_color),
                candidate.uci(),
            ),
        )
        return scored_moves[0].uci()


def build_chess_engine_client() -> IChessEngineClient:
    stockfish_client = StockfishEngineClient()
    if stockfish_client.is_available():
        return stockfish_client
    return MockChessEngineClient()
