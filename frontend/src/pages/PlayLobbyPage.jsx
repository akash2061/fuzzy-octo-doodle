import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import {
  DEFAULT_INCREMENT_SECONDS,
  DEFAULT_INITIAL_SECONDS,
  GAME_STATUS,
  MATCHMAKING_POLL_INTERVAL_MS,
  QUEUE_STATUS,
} from '../app/constants'
import { gameRoomPath, ROUTES } from '../app/routes'
import { formatTimeControl } from '../features/chess/gameFormatters'
import { gamesApi } from '../services/gamesApi'
import { matchmakingApi } from '../services/matchmakingApi'

export default function PlayLobbyPage() {
  const navigate = useNavigate()
  const [presets, setPresets] = useState([])
  const [selectedInitial, setSelectedInitial] = useState(DEFAULT_INITIAL_SECONDS)
  const [selectedIncrement, setSelectedIncrement] = useState(DEFAULT_INCREMENT_SECONDS)
  const [roomCodeInput, setRoomCodeInput] = useState('')
  const [activeGames, setActiveGames] = useState([])
  const [queueState, setQueueState] = useState({ status: QUEUE_STATUS.IDLE })
  const [errorMessage, setErrorMessage] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const loadLobbyData = useCallback(async () => {
    try {
      const [presetList, gamesList, currentQueue] = await Promise.all([
        gamesApi.fetchTimeControls(),
        gamesApi.fetchActiveGames(),
        matchmakingApi.fetchQueueStatus(),
      ])
      setPresets(presetList)
      setActiveGames(gamesList)
      setQueueState(currentQueue)
      if (currentQueue.status === QUEUE_STATUS.MATCHED && currentQueue.game_id) {
        navigate(gameRoomPath(currentQueue.game_id))
      }
    } catch (error) {
      setErrorMessage(error.message)
    }
  }, [navigate])

  useEffect(() => {
    loadLobbyData()
  }, [loadLobbyData])

  useEffect(() => {
    if (queueState.status !== QUEUE_STATUS.WAITING) {
      return undefined
    }
    const intervalId = window.setInterval(async () => {
      try {
        const nextQueue = await matchmakingApi.fetchQueueStatus()
        setQueueState(nextQueue)
        if (nextQueue.status === QUEUE_STATUS.MATCHED && nextQueue.game_id) {
          navigate(gameRoomPath(nextQueue.game_id))
        }
      } catch {
        return
      }
    }, MATCHMAKING_POLL_INTERVAL_MS)
    return () => window.clearInterval(intervalId)
  }, [queueState.status, navigate])

  const handleSelectPreset = (preset) => {
    setSelectedInitial(preset.initial_seconds)
    setSelectedIncrement(preset.increment_seconds)
  }

  const handleFindOnlineMatch = async () => {
    setErrorMessage('')
    setIsSubmitting(true)
    try {
      const result = await matchmakingApi.joinQueue({
        initial_seconds: Number(selectedInitial),
        increment_seconds: Number(selectedIncrement),
      })
      setQueueState(result)
      if (result.status === QUEUE_STATUS.MATCHED && result.game_id) {
        navigate(gameRoomPath(result.game_id))
      }
    } catch (error) {
      setErrorMessage(error.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleCancelMatchmaking = async () => {
    setErrorMessage('')
    try {
      await matchmakingApi.leaveQueue()
      setQueueState({ status: QUEUE_STATUS.IDLE })
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  const handleCreatePrivateRoom = async () => {
    setErrorMessage('')
    setIsSubmitting(true)
    try {
      const createdGame = await gamesApi.createGame({
        game_mode: 'PRIVATE',
        time_control: {
          initial_seconds: Number(selectedInitial),
          increment_seconds: Number(selectedIncrement),
        },
      })
      navigate(gameRoomPath(createdGame.game_id))
    } catch (error) {
      setErrorMessage(error.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  const handleJoinRoom = async (event) => {
    event.preventDefault()
    setErrorMessage('')
    setIsSubmitting(true)
    try {
      const joinedGame = await gamesApi.joinGame(roomCodeInput.trim().toUpperCase())
      navigate(gameRoomPath(joinedGame.game_id))
    } catch (error) {
      setErrorMessage(error.message)
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <div>
      {errorMessage && <div className="alert-error">{errorMessage}</div>}

      <div className="card">
        <h2 style={{ marginTop: 0 }}>Find Rated Online Opponent</h2>
        <p className="muted" style={{ marginTop: 0 }}>
          Starts within ±200 Elo, widens by +100 every 30s up to ±400, then offers an AI fallback.
        </p>

        <div className="preset-grid">
          {presets.map((preset) => {
            const isSelected =
              preset.initial_seconds === Number(selectedInitial) &&
              preset.increment_seconds === Number(selectedIncrement)
            return (
              <button
                key={`${preset.category}-${preset.label}`}
                type="button"
                className={`preset-btn ${isSelected ? 'preset-btn-selected' : ''}`}
                disabled={queueState.status === QUEUE_STATUS.WAITING}
                onClick={() => handleSelectPreset(preset)}
              >
                <span className="preset-label">{preset.label}</span>
                <span className="preset-category">{preset.category}</span>
              </button>
            )
          })}
        </div>

        <div className="row-actions" style={{ marginTop: '1rem' }}>
          <div className="form-group" style={{ flex: 1, marginBottom: 0 }}>
            <label htmlFor="custom-initial">Initial Seconds</label>
            <input
              id="custom-initial"
              type="number"
              min="30"
              max="7200"
              disabled={queueState.status === QUEUE_STATUS.WAITING}
              value={selectedInitial}
              onChange={(event) => setSelectedInitial(event.target.value)}
            />
          </div>
          <div className="form-group" style={{ flex: 1, marginBottom: 0 }}>
            <label htmlFor="custom-increment">Increment (sec)</label>
            <input
              id="custom-increment"
              type="number"
              min="0"
              max="120"
              disabled={queueState.status === QUEUE_STATUS.WAITING}
              value={selectedIncrement}
              onChange={(event) => setSelectedIncrement(event.target.value)}
            />
          </div>
        </div>

        {queueState.status === QUEUE_STATUS.WAITING ? (
          <div className="room-code-box" style={{ marginTop: '1rem', marginBottom: 0 }}>
            <div>
              <strong>Searching for opponent...</strong>
              <div className="muted" style={{ fontSize: '0.88rem' }}>
                Elapsed: {queueState.elapsed_seconds}s · Range: ±{queueState.current_range} Elo
                {queueState.ai_fallback_available && (
                  <span>
                    {' '}
                    · No opponent found yet.{' '}
                    <Link to={ROUTES.AI}>Play against AI instead</Link>.
                  </span>
                )}
              </div>
            </div>
            <button
              type="button"
              className="btn btn-danger"
              onClick={handleCancelMatchmaking}
            >
              Cancel
            </button>
          </div>
        ) : (
          <div className="row-actions" style={{ marginTop: '1rem' }}>
            <button
              type="button"
              className="btn"
              disabled={isSubmitting}
              onClick={handleFindOnlineMatch}
            >
              Find Rated Match
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={isSubmitting}
              onClick={handleCreatePrivateRoom}
            >
              Create Private Room
            </button>
          </div>
        )}
      </div>

      <div className="grid">
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Join Private Room</h2>
          <p className="muted">
            Enter a friend&apos;s room code to start immediately (rating range is ignored for private rooms).
          </p>

          <form onSubmit={handleJoinRoom}>
            <div className="form-group">
              <label htmlFor="room-code-input">Room Code</label>
              <input
                id="room-code-input"
                type="text"
                required
                minLength={4}
                maxLength={12}
                value={roomCodeInput}
                onChange={(event) => setRoomCodeInput(event.target.value.toUpperCase())}
                placeholder="e.g. ABCD1234"
              />
            </div>
            <button type="submit" className="btn" style={{ width: '100%' }} disabled={isSubmitting}>
              Join Game
            </button>
          </form>
        </div>

        <div className="card">
          <h2 style={{ marginTop: 0 }}>Local Two-Player</h2>
          <p className="muted">
            Play pass-and-play chess on one device (unrated and not saved).
          </p>
          <Link to={ROUTES.LOCAL} className="btn btn-secondary">
            Open Local Board
          </Link>
        </div>
      </div>

      <div className="card">
        <div className="section-header">
          <h2 style={{ margin: 0 }}>Active & Waiting Games</h2>
          <button type="button" className="btn btn-secondary" onClick={loadLobbyData}>
            Refresh
          </button>
        </div>

        {activeGames.length === 0 ? (
          <p className="muted" style={{ marginBottom: 0 }}>
            No active or waiting games yet. Find a rated match or create a room above.
          </p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Mode</th>
                <th>Time Control</th>
                <th>Players</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {activeGames.map((game) => (
                <tr key={game.game_id}>
                  <td>
                    <strong>{game.room_code || (game.is_rated ? 'RATED' : 'ONLINE')}</strong>
                  </td>
                  <td>
                    {formatTimeControl(
                      game.time_control_category,
                      game.initial_seconds,
                      game.increment_seconds
                    )}
                  </td>
                  <td>
                    {game.white_player?.username || 'White'} vs{' '}
                    {game.black_player?.username || 'Waiting...'}
                  </td>
                  <td>
                    <span className={`badge ${game.status === GAME_STATUS.ACTIVE ? 'badge-active' : ''}`}>
                      {game.status}
                    </span>
                  </td>
                  <td>
                    <Link to={gameRoomPath(game.game_id)} className="btn btn-secondary">
                      {game.status === GAME_STATUS.ACTIVE ? 'Resume' : 'Open Lobby'}
                    </Link>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
