import { apiRequest, getStoredToken } from './api'
import { API_ENDPOINTS } from './endpoints'

export const puzzlesApi = {
  fetchDailyPuzzle: () =>
    apiRequest(API_ENDPOINTS.PUZZLES.DAILY, { auth: Boolean(getStoredToken()) }),
  submitAttempt: (puzzleId, uciMove) =>
    apiRequest(API_ENDPOINTS.PUZZLES.ATTEMPT(puzzleId), {
      method: 'POST',
      body: { uci: uciMove },
      auth: Boolean(getStoredToken()),
    }),
  fetchHistory: () => apiRequest(API_ENDPOINTS.PUZZLES.HISTORY),
}
