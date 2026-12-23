export const SECONDS_PER_MINUTE = 60
export const MILLISECONDS_PER_SECOND = 1000
export const DEFAULT_INITIAL_SECONDS = 600
export const DEFAULT_INCREMENT_SECONDS = 0
export const DEFAULT_RECONNECT_TIMEOUT_SECONDS = 60

export const MATCHMAKING_POLL_INTERVAL_MS = 2000
export const AUTOPLAY_INTERVAL_MS = 900
export const CLIPBOARD_FEEDBACK_MS = 1800

export const GAME_STATUS = {
  WAITING: 'WAITING',
  ACTIVE: 'ACTIVE',
  COMPLETED: 'COMPLETED',
}

export const GAME_RESULT = {
  ONGOING: 'ONGOING',
  WHITE_WIN: 'WHITE_WIN',
  BLACK_WIN: 'BLACK_WIN',
  DRAW: 'DRAW',
}

export const QUEUE_STATUS = {
  IDLE: 'IDLE',
  WAITING: 'WAITING',
  MATCHED: 'MATCHED',
}

export const LEADERBOARD_PERIODS = [
  { key: 'global', label: 'Global' },
  { key: 'weekly', label: 'Weekly' },
  { key: 'monthly', label: 'Monthly' },
]
