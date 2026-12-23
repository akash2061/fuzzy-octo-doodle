import { useCallback, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { gameReplayPath, ROUTES } from '../app/routes'
import {
  formatDuration,
  formatRatingDelta,
  formatTermination,
  formatTimeControl,
} from '../features/chess/gameFormatters'
import { gamesApi } from '../services/gamesApi'

export default function MatchHistoryPage() {
  const [games, setGames] = useState([])
  const [errorMessage, setErrorMessage] = useState('')
  const [isLoading, setIsLoading] = useState(true)

  const loadHistory = useCallback(async () => {
    setIsLoading(true)
    setErrorMessage('')
    try {
      const historyList = await gamesApi.fetchMyGames()
      setGames(historyList)
    } catch (error) {
      setErrorMessage(error.message)
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    loadHistory()
  }, [loadHistory])

  const handleDownloadPgn = async (gameId) => {
    try {
      await gamesApi.downloadGamePgn(gameId)
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  return (
    <div className="card">
      <div className="section-header">
        <h2 style={{ margin: 0 }}>Match History</h2>
        <button type="button" className="btn btn-secondary" onClick={loadHistory}>
          Refresh
        </button>
      </div>

      {errorMessage && <div className="alert-error">{errorMessage}</div>}

      {isLoading ? (
        <p className="muted">Loading match history...</p>
      ) : games.length === 0 ? (
        <p className="muted">
          No completed games yet. <Link to={ROUTES.PLAY}>Play a game</Link> to build your history.
        </p>
      ) : (
        <table className="table">
          <thead>
            <tr>
              <th>Result</th>
              <th>Opponent</th>
              <th>Time Control</th>
              <th>Rating Change</th>
              <th>Moves</th>
              <th>Duration</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {games.map((game) => (
              <tr key={game.game_id}>
                <td>
                  <span
                    className={`badge ${
                      game.personal_result === 'WIN'
                        ? 'badge-active'
                        : game.personal_result === 'LOSS'
                          ? 'badge-suspended'
                          : ''
                    }`}
                  >
                    {game.personal_result}
                  </span>{' '}
                  <span className="muted" style={{ fontSize: '0.8rem' }}>
                    ({formatTermination(game.termination)})
                  </span>
                </td>
                <td>
                  {game.opponent?.username || 'Opponent'}{' '}
                  <span className="muted">({game.player_color})</span>
                </td>
                <td>
                  {formatTimeControl(
                    game.time_control_category,
                    game.initial_seconds,
                    game.increment_seconds
                  )}
                </td>
                <td>{formatRatingDelta(game.rating_delta)}</td>
                <td>{Math.ceil(game.move_count / 2)}</td>
                <td>{formatDuration(game.duration_seconds)}</td>
                <td className="row-actions">
                  <Link to={gameReplayPath(game.game_id)} className="btn btn-secondary">
                    Replay
                  </Link>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() => handleDownloadPgn(game.game_id)}
                  >
                    PGN
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  )
}
