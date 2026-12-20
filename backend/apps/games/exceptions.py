class GameDomainError(Exception):
    def __init__(self, message: str, code: str = "game_error"):
        super().__init__(message)
        self.message = message
        self.code = code


class GameNotFoundError(GameDomainError):
    def __init__(self, message: str = "Game not found."):
        super().__init__(message, code="game_not_found")


class GamePermissionError(GameDomainError):
    def __init__(self, message: str = "You are not a participant in this game."):
        super().__init__(message, code="forbidden")


class InvalidMoveError(GameDomainError):
    def __init__(self, message: str = "Illegal or malformed move."):
        super().__init__(message, code="invalid_move")


class StaleMoveError(GameDomainError):
    def __init__(self, message: str = "Game state has changed. Refresh and retry."):
        super().__init__(message, code="stale_move")


class InvalidGameStateError(GameDomainError):
    def __init__(self, message: str = "Action is not allowed in the current game state."):
        super().__init__(message, code="invalid_game_state")
