import { useCallback, useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { gameRoomPath, ROUTES } from '../app/routes'
import { gamesApi } from '../services/gamesApi'

const DEFAULT_INITIAL_SECONDS = 600
const DEFAULT_INCREMENT_SECONDS = 0

export default function PlayLobbyPage() {
  const navigate = useNavigate()
  const [presets, setPresets] = useState([])
  const [selectedInitial, setSelectedInitial] = useState(DEFAULT_INITIAL_SECONDS)
  const [selectedIncrement, setSelectedIncrement] = useState(DEFAULT_INCREMENT_SECONDS)
  const [roomCodeInput, setRoomCodeInput] = useState('')
  const [activeGames, setActiveGames] = useState([])
  const [errorMessage, setErrorMessage] = useState('')
  const [isSubmitting, setIsSubmitting] = useState(false)

  const loadLobbyData = useCallback(async () => {
    try {
      const [presetList, gamesList] = await Promise.all([
        gamesApi.fetchTimeControls(),
        gamesApi.fetchActiveGames(),
      ])
      setPresets(presetList)
      setActiveGames(gamesList)
    } catch (error) {
      setErrorMessage(error.message)
    }
  }, [])

  useEffect(() => {
    loadLobbyData()
  }, [loadLobbyData])

  const handleSelectPreset = (preset) => {
    setSelectedInitial(preset.initial_seconds)
    setSelectedIncrement(preset.increment_seconds)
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

      <div className="grid">
        <div className="card">
          <h2 style={{ marginTop: 0 }}>Create Private Room</h2>
          <p className="muted">
            Pick a Bullet, Blitz, Rapid, or Classical time control and share the generated room code with a friend.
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
                value={selectedIncrement}
                onChange={(event) => setSelectedIncrement(event.target.value)}
              />
            </div>
          </div>

          <button
            type="button"
            className="btn"
            style={{ width: '100%', marginTop: '1rem' }}
            disabled={isSubmitting}
            onClick={handleCreatePrivateRoom}
          >
            {isSubmitting ? 'Creating...' : 'Create Room'}
          </button>
        </div>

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

          <hr style={{ borderColor: 'var(--border)', margin: '1.25rem 0' }} />

          <h3 style={{ marginTop: 0 }}>Local Two-Player</h3>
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
            No active or waiting games yet. Create or join a room above.
          </p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Room Code</th>
                <th>Time Control</th>
                <th>Players</th>
                <th>Status</th>
                <th>Action</th>
              </tr>
            </thead>
            <tbody>
              {activeGames.map((game) => (
                <tr key={game.game_id}>
                  <td><strong>{game.room_code || 'MATCH'}</strong></td>
                  <td>
                    {game.time_control_category} ({Math.floor(game.initial_seconds / 60)}+{game.increment_seconds})
                  </td>
                  <td>
                    {game.white_player?.username || 'White'} vs {game.black_player?.username || 'Waiting...'}
                  </td>
                  <td>
                    <span className={`badge ${game.status === 'ACTIVE' ? 'badge-active' : ''}`}>
                      {game.status}
                    </span>
                  </td>
                  <td>
                    <Link to={gameRoomPath(game.game_id)} className="btn btn-secondary">
                      {game.status === 'ACTIVE' ? 'Resume' : 'Open Lobby'}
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
