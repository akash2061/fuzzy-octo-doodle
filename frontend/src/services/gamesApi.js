import { apiRequest, getStoredToken } from './api'
import { API_BASE_URL, API_ENDPOINTS } from './endpoints'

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
  fetchMyGames: () => apiRequest(API_ENDPOINTS.USERS.MY_GAMES),
  fetchGame: (gameId) => apiRequest(API_ENDPOINTS.GAMES.DETAIL(gameId)),
  fetchGameRecord: (gameId) =>
    apiRequest(API_ENDPOINTS.GAMES.RECORD(gameId), { auth: Boolean(getStoredToken()) }),
  resignGame: (gameId) => postRequest(API_ENDPOINTS.GAMES.RESIGN(gameId)),
  sendDrawAction: (gameId, drawAction) =>
    postRequest(API_ENDPOINTS.GAMES.DRAW(gameId), { action: drawAction }),
  checkTimeout: (gameId) => postRequest(API_ENDPOINTS.GAMES.TIMEOUT(gameId)),
  downloadGamePgn: async (gameId) => {
    const accessToken = getStoredToken()
    const headers = accessToken ? { Authorization: `Bearer ${accessToken}` } : {}
    const response = await fetch(
      `${API_BASE_URL}${API_ENDPOINTS.GAMES.EXPORT_PGN(gameId)}`,
      { headers }
    )
    if (!response.ok) {
      throw new Error(`Unable to export PGN (${response.status})`)
    }
    const pgnBlob = await response.blob()
    const objectUrl = window.URL.createObjectURL(pgnBlob)
    const link = document.createElement('a')
    link.href = objectUrl
    link.download = `game-${gameId}.pgn`
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(objectUrl)
  },
}
