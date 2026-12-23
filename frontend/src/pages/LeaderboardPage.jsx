import { useCallback, useEffect, useState } from 'react'
import { LEADERBOARD_PERIODS } from '../app/constants'
import { useAuth } from '../context/AuthContext'
import { ratingsApi } from '../services/ratingsApi'

export default function LeaderboardPage() {
  const { user } = useAuth()
  const [period, setPeriod] = useState('global')
  const [entries, setEntries] = useState([])
  const [statistics, setStatistics] = useState(null)
  const [errorMessage, setErrorMessage] = useState('')
  const [isLoading, setIsLoading] = useState(true)

  const loadLeaderboard = useCallback(async (selectedPeriod) => {
    setIsLoading(true)
    setErrorMessage('')
    try {
      const response = await ratingsApi.fetchLeaderboard(selectedPeriod)
      setEntries(response.entries)
    } catch (error) {
      setErrorMessage(error.message)
    } finally {
      setIsLoading(false)
    }
  }, [])

  useEffect(() => {
    loadLeaderboard(period)
  }, [period, loadLeaderboard])

  useEffect(() => {
    if (!user) {
      setStatistics(null)
      return
    }
    ratingsApi
      .fetchMyStatistics()
      .then(setStatistics)
      .catch(() => {})
  }, [user])

  return (
    <div>
      {errorMessage && <div className="alert-error">{errorMessage}</div>}

      {statistics && (
        <div className="card">
          <h2 style={{ marginTop: 0 }}>My Statistics</h2>
          <div className="stats-grid">
            <div className="stat-box">
              <div className="stat-value">{statistics.current_rating}</div>
              <div className="muted">Current Elo</div>
            </div>
            <div className="stat-box">
              <div className="stat-value">{statistics.peak_rating}</div>
              <div className="muted">Peak Elo</div>
            </div>
            <div className="stat-box">
              <div className="stat-value">{statistics.total_games}</div>
              <div className="muted">Completed Games</div>
            </div>
            <div className="stat-box">
              <div className="stat-value">
                {statistics.wins} / {statistics.losses} / {statistics.draws}
              </div>
              <div className="muted">W / L / D</div>
            </div>
            <div className="stat-box">
              <div className="stat-value">{statistics.win_rate}%</div>
              <div className="muted">Win Rate</div>
            </div>
          </div>
        </div>
      )}

      <div className="card">
        <div className="section-header">
          <h2 style={{ margin: 0 }}>Leaderboard</h2>
          <div className="row-actions">
            {LEADERBOARD_PERIODS.map((tab) => (
              <button
                key={tab.key}
                type="button"
                className={`btn ${period === tab.key ? '' : 'btn-secondary'}`}
                onClick={() => setPeriod(tab.key)}
              >
                {tab.label}
              </button>
            ))}
          </div>
        </div>

        {isLoading ? (
          <p className="muted">Loading rankings...</p>
        ) : entries.length === 0 ? (
          <p className="muted">No ranked games recorded for this period yet.</p>
        ) : (
          <table className="table">
            <thead>
              <tr>
                <th>Rank</th>
                <th>Player</th>
                <th>Rating</th>
                <th>W / L / D</th>
                <th>Rated Games</th>
              </tr>
            </thead>
            <tbody>
              {entries.map((entry) => (
                <tr key={entry.player_id}>
                  <td><strong>#{entry.rank}</strong></td>
                  <td>
                    {entry.username}{' '}
                    {entry.country && <span className="muted">({entry.country})</span>}
                  </td>
                  <td><strong>{entry.rating}</strong></td>
                  <td>
                    {entry.wins} / {entry.losses} / {entry.draws}
                  </td>
                  <td>{entry.total_games}</td>
                </tr>
              ))}
            </tbody>
          </table>
        )}
      </div>
    </div>
  )
}
