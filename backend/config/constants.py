API_PREFIX = "api/"
ADMIN_PREFIX = "admin/"

DEFAULT_API_PAGE_SIZE = 20
ACCESS_TOKEN_LIFETIME_HOURS = 2
REFRESH_TOKEN_LIFETIME_DAYS = 7

PROVISIONAL_ELO_RATING = 1200
ELO_K_FACTOR = 32
ELO_SCALE_FACTOR = 400
ELO_SCORE_WIN = 1.0
ELO_SCORE_DRAW = 0.5
ELO_SCORE_LOSS = 0.0
PERCENTAGE_SCALE = 100

MATCHMAKING_INITIAL_RANGE = 200
MATCHMAKING_WIDEN_STEP = 100
MATCHMAKING_WIDEN_INTERVAL_SECONDS = 30
MATCHMAKING_MAX_RANGE = 400
MATCHMAKING_AI_FALLBACK_SECONDS = 90
QUEUE_STATUS_IDLE = "IDLE"

AI_DIFFICULTY_BEGINNER = "BEGINNER"
AI_DIFFICULTY_INTERMEDIATE = "INTERMEDIATE"
AI_DIFFICULTY_ADVANCED = "ADVANCED"
AI_DIFFICULTY_MASTER = "MASTER"
AI_GUEST_ALLOWED_DIFFICULTIES = (AI_DIFFICULTY_BEGINNER, AI_DIFFICULTY_INTERMEDIATE)
AI_DIFFICULTY_SETTINGS = (
    {
        "key": AI_DIFFICULTY_BEGINNER,
        "label": "Beginner",
        "guest_allowed": True,
        "skill_level": 2,
        "depth": 4,
        "time_limit_seconds": 0.1,
    },
    {
        "key": AI_DIFFICULTY_INTERMEDIATE,
        "label": "Intermediate",
        "guest_allowed": True,
        "skill_level": 8,
        "depth": 8,
        "time_limit_seconds": 0.25,
    },
    {
        "key": AI_DIFFICULTY_ADVANCED,
        "label": "Advanced",
        "guest_allowed": False,
        "skill_level": 14,
        "depth": 12,
        "time_limit_seconds": 0.4,
    },
    {
        "key": AI_DIFFICULTY_MASTER,
        "label": "Master",
        "guest_allowed": False,
        "skill_level": 20,
        "depth": 16,
        "time_limit_seconds": 0.6,
    },
)
AI_GUEST_GAME_ID = "guest"
AI_ENGINE_STOCKFISH = "STOCKFISH"
AI_ENGINE_MOCK = "MOCK"
AI_OPPONENT_DISPLAY_NAME = "Computer AI"

PUZZLE_HISTORY_LIMIT = 20

LEADERBOARD_PERIOD_GLOBAL = "global"
LEADERBOARD_PERIOD_WEEKLY = "weekly"
LEADERBOARD_PERIOD_MONTHLY = "monthly"
LEADERBOARD_WEEKLY_DAYS = 7
LEADERBOARD_MONTHLY_DAYS = 30
LEADERBOARD_DEFAULT_LIMIT = 50
RECENT_RATING_HISTORY_LIMIT = 20
PUBLIC_RATING_HISTORY_LIMIT = 10

MIN_USERNAME_LENGTH = 3
MAX_USERNAME_LENGTH = 50
MIN_PASSWORD_LENGTH = 8
MAX_BIO_LENGTH = 500
MAX_COUNTRY_LENGTH = 64

MIN_REPORT_REASON_LENGTH = 3
MAX_REPORT_TEXT_LENGTH = 1000

BEARER_TOKEN_TYPE = "bearer"
EDITABLE_PROFILE_FIELDS = ("bio", "avatar_url", "country")

SUSPENDED_ACCOUNT_MESSAGE = "Account is suspended. Contact an administrator."

ROOM_CODE_LENGTH = 8
ROOM_CODE_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
MAX_ROOM_CODE_GENERATION_ATTEMPTS = 10

MIN_INITIAL_SECONDS = 30
MAX_INITIAL_SECONDS = 7200
MIN_INCREMENT_SECONDS = 0
MAX_INCREMENT_SECONDS = 120
DEFAULT_INITIAL_SECONDS = 600
DEFAULT_INCREMENT_SECONDS = 0
MILLISECONDS_PER_SECOND = 1000
ESTIMATED_MOVES_FOR_TIME_CONTROL = 40
BULLET_MAX_ESTIMATED_SECONDS = 179
BLITZ_MAX_ESTIMATED_SECONDS = 599
RAPID_MAX_ESTIMATED_SECONDS = 1799

DEFAULT_RECONNECT_TIMEOUT_SECONDS = 60
MAX_WEBSOCKET_MESSAGE_BYTES = 4096

WS_CLOSE_UNAUTHORIZED = 4401
WS_CLOSE_FORBIDDEN = 4403
WS_CLOSE_NOT_FOUND = 4404

GAME_GROUP_PREFIX = "game_"
WS_GAMES_ROUTE = r"^ws/games/(?P<game_id>[0-9a-f-]+)/$"

TIME_CONTROL_PRESETS = (
    {"category": "BULLET", "label": "1 + 0", "initial_seconds": 60, "increment_seconds": 0},
    {"category": "BULLET", "label": "2 + 1", "initial_seconds": 120, "increment_seconds": 1},
    {"category": "BLITZ", "label": "3 + 0", "initial_seconds": 180, "increment_seconds": 0},
    {"category": "BLITZ", "label": "3 + 2", "initial_seconds": 180, "increment_seconds": 2},
    {"category": "BLITZ", "label": "5 + 0", "initial_seconds": 300, "increment_seconds": 0},
    {"category": "BLITZ", "label": "5 + 3", "initial_seconds": 300, "increment_seconds": 3},
    {"category": "RAPID", "label": "10 + 0", "initial_seconds": 600, "increment_seconds": 0},
    {"category": "RAPID", "label": "10 + 5", "initial_seconds": 600, "increment_seconds": 5},
    {"category": "RAPID", "label": "15 + 10", "initial_seconds": 900, "increment_seconds": 10},
    {"category": "CLASSICAL", "label": "30 + 0", "initial_seconds": 1800, "increment_seconds": 0},
    {"category": "CLASSICAL", "label": "30 + 20", "initial_seconds": 1800, "increment_seconds": 20},
)

WS_INBOUND_EVENTS = {
    "JOIN": "game.join",
    "MOVE": "game.move",
    "RESIGN": "game.resign",
    "DRAW": "game.draw",
    "CLOCK": "game.clock",
    "RECONNECT": "game.reconnect",
}

WS_OUTBOUND_EVENTS = {
    "STATE": "game.state",
    "CLOCK": "game.clock",
    "ERROR": "game.error",
    "PLAYER_STATUS": "game.player_status",
}

API_ROUTES = {
    "HEALTH": "health",
    "AUTH_REGISTER": "auth/register",
    "AUTH_LOGIN": "auth/login",
    "AUTH_LOGOUT": "auth/logout",
    "AUTH_CHANGE_PASSWORD": "auth/change-password",
    "USERS_ME": "users/me",
    "USERS_ME_GAMES": "users/me/games",
    "USERS_ME_STATISTICS": "users/me/statistics",
    "LEADERBOARD": "leaderboard",
    "PLAYER_RATING": "players/<int:player_id>/rating",
    "REPORT_CREATE": "reports",
    "REPORT_MINE": "reports/mine",
    "ADMIN_REPORTS": "admin/reports",
    "ADMIN_REPORT_REVIEW": "admin/reports/<int:report_id>",
    "ADMIN_USERS": "admin/users",
    "ADMIN_USER_SUSPEND": "admin/users/<int:user_id>/suspend",
    "ADMIN_USER_RESTORE": "admin/users/<int:user_id>/restore",
    "GAMES_LIST_CREATE": "games",
    "GAMES_JOIN": "games/join",
    "GAMES_ACTIVE": "games/active",
    "GAMES_TIME_CONTROLS": "games/time-controls",
    "GAMES_DETAIL": "games/<uuid:game_id>",
    "GAMES_RECORD": "games/<uuid:game_id>/record",
    "GAMES_EXPORT_PGN": "games/<uuid:game_id>/export/pgn",
    "GAMES_RESIGN": "games/<uuid:game_id>/resign",
    "GAMES_DRAW": "games/<uuid:game_id>/draw",
    "GAMES_TIMEOUT": "games/<uuid:game_id>/timeout",
    "MATCHMAKING_QUEUE": "matchmaking/queue",
    "AI_DIFFICULTIES": "ai/difficulties",
    "AI_GAMES_CREATE": "ai/games",
    "AI_GAMES_GUEST_MOVE": "ai/games/guest/move",
    "AI_GAMES_DETAIL": "ai/games/<uuid:game_id>",
    "AI_GAMES_MOVE": "ai/games/<uuid:game_id>/move",
    "AI_GAMES_RESIGN": "ai/games/<uuid:game_id>/resign",
    "PUZZLES_DAILY": "puzzles/daily",
    "PUZZLES_ATTEMPT": "puzzles/<int:puzzle_id>/attempts",
    "PUZZLES_HISTORY": "puzzles/history",
}

URL_NAMES = {
    "HEALTH": "health-check",
    "AUTH_REGISTER": "auth-register",
    "AUTH_LOGIN": "auth-login",
    "AUTH_LOGOUT": "auth-logout",
    "AUTH_CHANGE_PASSWORD": "auth-change-password",
    "USERS_ME": "users-me",
    "USERS_ME_GAMES": "users-me-games",
    "USERS_ME_STATISTICS": "users-me-statistics",
    "LEADERBOARD": "leaderboard",
    "PLAYER_RATING": "player-rating",
    "REPORT_CREATE": "report-create",
    "REPORT_MINE": "report-mine",
    "ADMIN_REPORTS": "admin-report-list",
    "ADMIN_REPORT_REVIEW": "admin-report-review",
    "ADMIN_USERS": "admin-user-list",
    "ADMIN_USER_SUSPEND": "admin-user-suspend",
    "ADMIN_USER_RESTORE": "admin-user-restore",
    "GAMES_LIST_CREATE": "games-create",
    "GAMES_JOIN": "games-join",
    "GAMES_ACTIVE": "games-active",
    "GAMES_TIME_CONTROLS": "games-time-controls",
    "GAMES_DETAIL": "games-detail",
    "GAMES_RECORD": "games-record",
    "GAMES_EXPORT_PGN": "games-export-pgn",
    "GAMES_RESIGN": "games-resign",
    "GAMES_DRAW": "games-draw",
    "GAMES_TIMEOUT": "games-timeout",
    "MATCHMAKING_QUEUE": "matchmaking-queue",
    "AI_DIFFICULTIES": "ai-difficulties",
    "AI_GAMES_CREATE": "ai-games-create",
    "AI_GAMES_GUEST_MOVE": "ai-games-guest-move",
    "AI_GAMES_DETAIL": "ai-games-detail",
    "AI_GAMES_MOVE": "ai-games-move",
    "AI_GAMES_RESIGN": "ai-games-resign",
    "PUZZLES_DAILY": "puzzles-daily",
    "PUZZLES_ATTEMPT": "puzzles-attempt",
    "PUZZLES_HISTORY": "puzzles-history",
}
