from abc import ABC, abstractmethod
from dataclasses import dataclass

from apps.games.engine import OUTCOME_BLACK_WIN, OUTCOME_WHITE_WIN
from config.constants import (
    ELO_K_FACTOR,
    ELO_SCALE_FACTOR,
    ELO_SCORE_DRAW,
    ELO_SCORE_LOSS,
    ELO_SCORE_WIN,
)


@dataclass(frozen=True)
class EloPairUpdate:
    white_old_rating: int
    white_new_rating: int
    white_delta: int
    black_old_rating: int
    black_new_rating: int
    black_delta: int


class IRatingCalculator(ABC):
    @abstractmethod
    def expected_score(self, player_rating: int, opponent_rating: int) -> float:
        raise NotImplementedError

    @abstractmethod
    def calculate_new_rating(
        self,
        player_rating: int,
        opponent_rating: int,
        actual_score: float,
    ) -> int:
        raise NotImplementedError

    @abstractmethod
    def calculate_pair(
        self,
        white_rating: int,
        black_rating: int,
        white_actual_score: float,
    ) -> EloPairUpdate:
        raise NotImplementedError


class StandardEloCalculator(IRatingCalculator):
    def __init__(self, k_factor: int = ELO_K_FACTOR):
        self.k_factor = k_factor

    def expected_score(self, player_rating: int, opponent_rating: int) -> float:
        exponent = (opponent_rating - player_rating) / ELO_SCALE_FACTOR
        return 1.0 / (1.0 + (10.0 ** exponent))

    def calculate_new_rating(
        self,
        player_rating: int,
        opponent_rating: int,
        actual_score: float,
    ) -> int:
        expected = self.expected_score(player_rating, opponent_rating)
        updated_rating = player_rating + self.k_factor * (actual_score - expected)
        return round(updated_rating)

    def calculate_pair(
        self,
        white_rating: int,
        black_rating: int,
        white_actual_score: float,
    ) -> EloPairUpdate:
        black_actual_score = ELO_SCORE_WIN - white_actual_score
        white_new_rating = self.calculate_new_rating(
            white_rating,
            black_rating,
            white_actual_score,
        )
        black_new_rating = self.calculate_new_rating(
            black_rating,
            white_rating,
            black_actual_score,
        )
        return EloPairUpdate(
            white_old_rating=white_rating,
            white_new_rating=white_new_rating,
            white_delta=white_new_rating - white_rating,
            black_old_rating=black_rating,
            black_new_rating=black_new_rating,
            black_delta=black_new_rating - black_rating,
        )


def actual_scores_for_result(game_result: str) -> tuple[float, str, str]:
    if game_result == OUTCOME_WHITE_WIN:
        return ELO_SCORE_WIN, "WIN", "LOSS"
    if game_result == OUTCOME_BLACK_WIN:
        return ELO_SCORE_LOSS, "LOSS", "WIN"
    return ELO_SCORE_DRAW, "DRAW", "DRAW"
