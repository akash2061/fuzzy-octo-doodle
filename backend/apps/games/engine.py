from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Sequence

import chess
import chess.pgn

from .exceptions import InvalidMoveError

COLOR_WHITE = "WHITE"
COLOR_BLACK = "BLACK"

OUTCOME_ONGOING = "ONGOING"
OUTCOME_WHITE_WIN = "WHITE_WIN"
OUTCOME_BLACK_WIN = "BLACK_WIN"
OUTCOME_DRAW = "DRAW"

TERMINATION_NONE = "NONE"
TERMINATION_CHECKMATE = "CHECKMATE"
TERMINATION_STALEMATE = "STALEMATE"
TERMINATION_INSUFFICIENT_MATERIAL = "INSUFFICIENT_MATERIAL"
TERMINATION_REPETITION = "REPETITION"
TERMINATION_FIFTY_MOVE = "FIFTY_MOVE"

PGN_RESULT_BY_OUTCOME = {
    OUTCOME_WHITE_WIN: "1-0",
    OUTCOME_BLACK_WIN: "0-1",
    OUTCOME_DRAW: "1/2-1/2",
    OUTCOME_ONGOING: "*",
}

FIFTY_MOVE_HALF_MOVE_LIMIT = 100
THREEFOLD_REPETITION_COUNT = 3


@dataclass(frozen=True)
class MoveEvaluation:
    uci: str
    san: str
    fen_after: str
    next_turn: str
    is_check: bool
    outcome: str
    termination: str
    castling_rights: str
    en_passant_square: str | None
    halfmove_clock: int
    fullmove_number: int


class IChessEngine(ABC):
    @abstractmethod
    def starting_fen(self) -> str:
        raise NotImplementedError

    @abstractmethod
    def build_move_uci(
        self,
        from_square: str,
        to_square: str,
        promotion: str | None = None,
    ) -> str:
        raise NotImplementedError

    @abstractmethod
    def get_turn(self, fen: str) -> str:
        raise NotImplementedError

    @abstractmethod
    def get_legal_moves(self, fen: str) -> list[str]:
        raise NotImplementedError

    @abstractmethod
    def is_in_check(self, fen: str) -> bool:
        raise NotImplementedError

    @abstractmethod
    def apply_move(
        self,
        fen: str,
        uci_move: str,
        move_history_uci: Sequence[str] = (),
    ) -> MoveEvaluation:
        raise NotImplementedError

    @abstractmethod
    def build_pgn(
        self,
        *,
        move_history_uci: Sequence[str],
        white_name: str,
        black_name: str,
        outcome: str,
        event_name: str = "Chess Game Application",
        date_str: str = "????.??.??",
    ) -> str:
        raise NotImplementedError


class ChessRulesEngine(IChessEngine):
    def starting_fen(self) -> str:
        return chess.STARTING_FEN

    def build_move_uci(
        self,
        from_square: str,
        to_square: str,
        promotion: str | None = None,
    ) -> str:
        cleaned_from = from_square.strip().lower()
        cleaned_to = to_square.strip().lower()
        cleaned_promotion = promotion.strip().lower() if promotion else ""
        return f"{cleaned_from}{cleaned_to}{cleaned_promotion}"

    def get_turn(self, fen: str) -> str:
        board = chess.Board(fen)
        return COLOR_WHITE if board.turn == chess.WHITE else COLOR_BLACK

    def get_legal_moves(self, fen: str) -> list[str]:
        board = chess.Board(fen)
        return [move.uci() for move in board.legal_moves]

    def is_in_check(self, fen: str) -> bool:
        board = chess.Board(fen)
        return board.is_check()

    def _build_board(self, fen: str, move_history_uci: Sequence[str]) -> chess.Board:
        if not move_history_uci:
            return chess.Board(fen)

        board = chess.Board()
        for historical_uci in move_history_uci:
            board.push_uci(historical_uci)
        if board.fen() != fen:
            return chess.Board(fen)
        return board

    def _parse_legal_move(self, board: chess.Board, uci_move: str) -> chess.Move:
        normalized_uci = uci_move.strip().lower()
        try:
            parsed_move = chess.Move.from_uci(normalized_uci)
        except ValueError:
            raise InvalidMoveError("Move format must be valid UCI notation (e.g. e2e4 or e7e8q).")

        if parsed_move not in board.legal_moves:
            raise InvalidMoveError("Illegal move for the current board position.")
        return parsed_move

    def _evaluate_outcome(self, board: chess.Board) -> tuple[str, str]:
        if board.is_checkmate():
            winner_outcome = OUTCOME_BLACK_WIN if board.turn == chess.WHITE else OUTCOME_WHITE_WIN
            return winner_outcome, TERMINATION_CHECKMATE

        if board.is_stalemate():
            return OUTCOME_DRAW, TERMINATION_STALEMATE

        if board.is_insufficient_material():
            return OUTCOME_DRAW, TERMINATION_INSUFFICIENT_MATERIAL

        if board.is_repetition(THREEFOLD_REPETITION_COUNT):
            return OUTCOME_DRAW, TERMINATION_REPETITION

        if board.halfmove_clock >= FIFTY_MOVE_HALF_MOVE_LIMIT:
            return OUTCOME_DRAW, TERMINATION_FIFTY_MOVE

        return OUTCOME_ONGOING, TERMINATION_NONE

    def apply_move(
        self,
        fen: str,
        uci_move: str,
        move_history_uci: Sequence[str] = (),
    ) -> MoveEvaluation:
        board = self._build_board(fen, move_history_uci)
        legal_move = self._parse_legal_move(board, uci_move)
        san_notation = board.san(legal_move)
        board.push(legal_move)

        outcome, termination = self._evaluate_outcome(board)
        next_turn = COLOR_WHITE if board.turn == chess.WHITE else COLOR_BLACK
        en_passant_name = chess.square_name(board.ep_square) if board.ep_square is not None else None

        return MoveEvaluation(
            uci=legal_move.uci(),
            san=san_notation,
            fen_after=board.fen(),
            next_turn=next_turn,
            is_check=board.is_check(),
            outcome=outcome,
            termination=termination,
            castling_rights=board.castling_xfen(),
            en_passant_square=en_passant_name,
            halfmove_clock=board.halfmove_clock,
            fullmove_number=board.fullmove_number,
        )

    def build_pgn(
        self,
        *,
        move_history_uci: Sequence[str],
        white_name: str,
        black_name: str,
        outcome: str,
        event_name: str = "Chess Game Application",
        date_str: str = "????.??.??",
    ) -> str:
        pgn_game = chess.pgn.Game()
        pgn_game.headers["Event"] = event_name
        pgn_game.headers["Date"] = date_str
        pgn_game.headers["White"] = white_name
        pgn_game.headers["Black"] = black_name
        pgn_game.headers["Result"] = PGN_RESULT_BY_OUTCOME.get(outcome, "*")

        board = pgn_game.board()
        current_node = pgn_game
        for uci_move in move_history_uci:
            parsed_move = chess.Move.from_uci(uci_move)
            if parsed_move not in board.legal_moves:
                break
            current_node = current_node.add_variation(parsed_move)
            board.push(parsed_move)

        exporter = chess.pgn.StringExporter(headers=True, variations=False, comments=False)
        return pgn_game.accept(exporter)
