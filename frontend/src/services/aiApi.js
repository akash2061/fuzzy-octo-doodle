import { apiRequest, getStoredToken } from './api'
import { API_ENDPOINTS } from './endpoints'

export const aiApi = {
  fetchDifficulties: () =>
    apiRequest(API_ENDPOINTS.AI.DIFFICULTIES, { auth: false }),
  createGame: (payload) =>
    apiRequest(API_ENDPOINTS.AI.CREATE_GAME, {
      method: 'POST',
      body: payload,
      auth: Boolean(getStoredToken()),
    }),
  submitMove: (gameId, payload) =>
    apiRequest(API_ENDPOINTS.AI.MOVE(gameId), { method: 'POST', body: payload }),
  submitGuestMove: (payload) =>
    apiRequest(API_ENDPOINTS.AI.GUEST_MOVE, {
      method: 'POST',
      body: payload,
      auth: false,
    }),
  resignGame: (gameId) =>
    apiRequest(API_ENDPOINTS.AI.RESIGN(gameId), { method: 'POST' }),
}
