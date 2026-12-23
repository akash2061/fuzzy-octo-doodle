export const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api'

export const WS_BASE_URL =
  import.meta.env.VITE_WS_BASE_URL || 'ws://127.0.0.1:8000/ws'

export const API_ENDPOINTS = {
  AUTH: {
    REGISTER: '/auth/register',
    LOGIN: '/auth/login',
    LOGOUT: '/auth/logout',
    CHANGE_PASSWORD: '/auth/change-password',
  },
  USERS: {
    ME: '/users/me',
    MY_GAMES: '/users/me/games',
    MY_STATISTICS: '/users/me/statistics',
  },
  MATCHMAKING: {
    QUEUE: '/matchmaking/queue',
  },
  RATINGS: {
    LEADERBOARD: '/leaderboard',
    PLAYER_RATING: (playerId) => `/players/${playerId}/rating`,
  },
  AI: {
    DIFFICULTIES: '/ai/difficulties',
    CREATE_GAME: '/ai/games',
    GUEST_MOVE: '/ai/games/guest/move',
    DETAIL: (gameId) => `/ai/games/${gameId}`,
    MOVE: (gameId) => `/ai/games/${gameId}/move`,
    RESIGN: (gameId) => `/ai/games/${gameId}/resign`,
  },
  PUZZLES: {
    DAILY: '/puzzles/daily',
    ATTEMPT: (puzzleId) => `/puzzles/${puzzleId}/attempts`,
    HISTORY: '/puzzles/history',
  },
  GAMES: {
    CREATE: '/games',
    JOIN: '/games/join',
    ACTIVE: '/games/active',
    TIME_CONTROLS: '/games/time-controls',
    DETAIL: (gameId) => `/games/${gameId}`,
    RECORD: (gameId) => `/games/${gameId}/record`,
    EXPORT_PGN: (gameId) => `/games/${gameId}/export/pgn`,
    RESIGN: (gameId) => `/games/${gameId}/resign`,
    DRAW: (gameId) => `/games/${gameId}/draw`,
    TIMEOUT: (gameId) => `/games/${gameId}/timeout`,
  },
  REPORTS: {
    CREATE: '/reports',
    MINE: '/reports/mine',
  },
  ADMIN: {
    REPORTS: '/admin/reports',
    REPORT_DETAIL: (reportId) => `/admin/reports/${reportId}`,
    USERS: '/admin/users',
    SUSPEND_USER: (userId) => `/admin/users/${userId}/suspend`,
    RESTORE_USER: (userId) => `/admin/users/${userId}/restore`,
  },
}

export const WS_ENDPOINTS = {
  GAME: (gameId, accessToken) =>
    `${WS_BASE_URL}/games/${gameId}/?token=${encodeURIComponent(accessToken)}`,
}
