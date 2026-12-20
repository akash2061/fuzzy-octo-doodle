API_PREFIX = "api/"
ADMIN_PREFIX = "admin/"

PROVISIONAL_ELO_RATING = 1200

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
    "GAMES_RESIGN": "games/<uuid:game_id>/resign",
    "GAMES_DRAW": "games/<uuid:game_id>/draw",
    "GAMES_TIMEOUT": "games/<uuid:game_id>/timeout",
}

URL_NAMES = {
    "HEALTH": "health-check",
    "AUTH_REGISTER": "auth-register",
    "AUTH_LOGIN": "auth-login",
    "AUTH_LOGOUT": "auth-logout",
    "AUTH_CHANGE_PASSWORD": "auth-change-password",
    "USERS_ME": "users-me",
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
    "GAMES_RESIGN": "games-resign",
    "GAMES_DRAW": "games-draw",
    "GAMES_TIMEOUT": "games-timeout",
}
