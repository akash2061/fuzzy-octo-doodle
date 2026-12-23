import { apiRequest } from './api'
import { API_ENDPOINTS } from './endpoints'

export const ratingsApi = {
  fetchMyStatistics: () => apiRequest(API_ENDPOINTS.USERS.MY_STATISTICS),
  fetchLeaderboard: (period = 'global') =>
    apiRequest(`${API_ENDPOINTS.RATINGS.LEADERBOARD}?period=${encodeURIComponent(period)}`, {
      auth: false,
    }),
  fetchPlayerRating: (playerId) =>
    apiRequest(API_ENDPOINTS.RATINGS.PLAYER_RATING(playerId), { auth: false }),
}
