import { apiRequest } from './api'
import { API_ENDPOINTS } from './endpoints'

export const matchmakingApi = {
  fetchQueueStatus: () => apiRequest(API_ENDPOINTS.MATCHMAKING.QUEUE),
  joinQueue: (timeControl) =>
    apiRequest(API_ENDPOINTS.MATCHMAKING.QUEUE, {
      method: 'POST',
      body: { time_control: timeControl },
    }),
  leaveQueue: () =>
    apiRequest(API_ENDPOINTS.MATCHMAKING.QUEUE, { method: 'DELETE' }),
}
