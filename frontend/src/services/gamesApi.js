import { apiRequest } from './api'
import { API_ENDPOINTS } from './endpoints'

const HTTP_POST = 'POST'

function postRequest(endpoint, body) {
  return apiRequest(endpoint, { method: HTTP_POST, body })
}

export const gamesApi = {
  fetchTimeControls: () =>
    apiRequest(API_ENDPOINTS.GAMES.TIME_CONTROLS, { auth: false }),
  createGame: (gameRequest) =>
    postRequest(API_ENDPOINTS.GAMES.CREATE, gameRequest),
  joinGame: (roomCode) =>
    postRequest(API_ENDPOINTS.GAMES.JOIN, { room_code: roomCode }),
  fetchActiveGames: () => apiRequest(API_ENDPOINTS.GAMES.ACTIVE),
  fetchGame: (gameId) => apiRequest(API_ENDPOINTS.GAMES.DETAIL(gameId)),
  resignGame: (gameId) => postRequest(API_ENDPOINTS.GAMES.RESIGN(gameId)),
  sendDrawAction: (gameId, drawAction) =>
    postRequest(API_ENDPOINTS.GAMES.DRAW(gameId), { action: drawAction }),
  checkTimeout: (gameId) => postRequest(API_ENDPOINTS.GAMES.TIMEOUT(gameId)),
}
