import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { AUTOPLAY_INTERVAL_MS, CLIPBOARD_FEEDBACK_MS } from '../app/constants'
import { ROUTES } from '../app/routes'
import ChessBoard from '../components/ChessBoard'
import { BOARD_THEMES, DEFAULT_BOARD_THEME } from '../features/chess/boardThemes'
import { STARTING_FEN } from '../features/chess/fenUtils'
import {
  formatOutcomeLabel,
  formatSignedDelta,
  formatTimeControl,
  groupMovesIntoPairs,
} from '../features/chess/gameFormatters'
import { gamesApi } from '../services/gamesApi'

function formatRatingChange(ratingChanges, playerId) {
  const entry = ratingChanges?.[String(playerId)]
  if (!entry) {
    return ''
  }
  return ` (${entry.old_rating} → ${entry.new_rating}, ${formatSignedDelta(entry.rating_delta)})`
}

export default function GameReplayPage() {
  const { gameId } = useParams()
  const [record, setRecord] = useState(null)
  const [plyIndex, setPlyIndex] = useState(0)
  const [isAutoPlaying, setIsAutoPlaying] = useState(false)
  const [flipped, setFlipped] = useState(false)
  const [boardTheme, setBoardTheme] = useState(DEFAULT_BOARD_THEME)
  const [copiedShareLink, setCopiedShareLink] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')

  useEffect(() => {
    let active = true
    gamesApi
      .fetchGameRecord(gameId)
      .then((loadedRecord) => {
        if (active) {
          setRecord(loadedRecord)
          setPlyIndex(loadedRecord.moves.length)
        }
      })
      .catch((error) => {
        if (active) {
          setErrorMessage(error.message)
        }
      })
    return () => {
      active = false
    }
  }, [gameId])

  useEffect(() => {
    if (!isAutoPlaying || !record) {
      return undefined
    }
    const intervalId = window.setInterval(() => {
      setPlyIndex((previousPly) => {
        if (previousPly >= record.moves.length) {
          setIsAutoPlaying(false)
          return previousPly
        }
        return previousPly + 1
      })
    }, AUTOPLAY_INTERVAL_MS)
    return () => window.clearInterval(intervalId)
  }, [isAutoPlaying, record])

  if (!record) {
    return (
      <div className="card">
        {errorMessage ? (
          <div className="alert-error">{errorMessage}</div>
        ) : (
          <p className="muted">Loading game replay...</p>
        )}
        <Link to={ROUTES.HOME} className="btn btn-secondary">
          Back to Dashboard
        </Link>
      </div>
    )
  }

  const totalPlies = record.moves.length
  const currentMove = plyIndex > 0 ? record.moves[plyIndex - 1] : null
  const displayFen = currentMove ? currentMove.fen_after : STARTING_FEN
  const lastMoveUci = currentMove ? currentMove.uci : ''

  const handleCopyShareLink = async () => {
    try {
      await navigator.clipboard.writeText(window.location.href)
      setCopiedShareLink(true)
      window.setTimeout(() => setCopiedShareLink(false), CLIPBOARD_FEEDBACK_MS)
    } catch {
      setErrorMessage('Could not copy link. Copy it from your browser address bar.')
    }
  }

  const handleDownloadPgn = async () => {
    try {
      await gamesApi.downloadGamePgn(gameId)
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  const movePairs = groupMovesIntoPairs(record.moves)

  return (
    <div className="game-layout">
      <div className="board-column">
        <div className="player-bar">
          <strong>
            {record.black_player?.username || 'Black'}
            {formatRatingChange(record.rating_changes, record.black_player?.id)}
          </strong>
          <span className="badge">Black</span>
        </div>

        <ChessBoard
          fen={displayFen}
          legalMoves={[]}
          lastMoveUci={lastMoveUci}
          flipped={flipped}
          interactive={false}
          boardTheme={boardTheme}
          onMoveAttempt={() => {}}
        />

        <div className="player-bar">
          <strong>
            {record.white_player?.username || 'White'}
            {formatRatingChange(record.rating_changes, record.white_player?.id)}
          </strong>
          <span className="badge">White</span>
        </div>
      </div>

      <div className="side-column">
        <div className="card">
          <div className="section-header" style={{ marginBottom: '0.5rem' }}>
            <h3 style={{ margin: 0 }}>Game Replay</h3>
            <span className={`badge ${record.is_rated ? 'badge-active' : ''}`}>
              {record.is_rated ? 'RATED' : 'CASUAL'}
            </span>
          </div>

          <p className="muted" style={{ marginTop: 0 }}>
            {formatTimeControl(
              record.time_control_category,
              record.initial_seconds,
              record.increment_seconds
            )}{' '}
            · {formatOutcomeLabel(record.result, record.termination)}
          </p>

          {errorMessage && <div className="alert-error">{errorMessage}</div>}

          <div className="row-actions" style={{ marginBottom: '0.75rem' }}>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={plyIndex === 0}
              onClick={() => {
                setIsAutoPlaying(false)
                setPlyIndex(0)
              }}
            >
              |&lt;
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={plyIndex === 0}
              onClick={() => {
                setIsAutoPlaying(false)
                setPlyIndex((value) => Math.max(0, value - 1))
              }}
            >
              &lt;
            </button>
            <button
              type="button"
              className="btn"
              onClick={() => {
                if (plyIndex >= totalPlies) {
                  setPlyIndex(0)
                }
                setIsAutoPlaying((playing) => !playing)
              }}
            >
              {isAutoPlaying ? 'Pause' : 'Play'}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={plyIndex >= totalPlies}
              onClick={() => {
                setIsAutoPlaying(false)
                setPlyIndex((value) => Math.min(totalPlies, value + 1))
              }}
            >
              &gt;
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={plyIndex >= totalPlies}
              onClick={() => {
                setIsAutoPlaying(false)
                setPlyIndex(totalPlies)
              }}
            >
              &gt;|
            </button>
          </div>

          <div className="row-actions" style={{ marginBottom: '0.75rem' }}>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setFlipped((previousFlipped) => !previousFlipped)}
            >
              Flip
            </button>
            <button type="button" className="btn btn-secondary" onClick={handleDownloadPgn}>
              Download PGN
            </button>
            <button type="button" className="btn btn-secondary" onClick={handleCopyShareLink}>
              {copiedShareLink ? 'Link Copied!' : 'Copy Share Link'}
            </button>
          </div>

          <div className="form-group" style={{ marginBottom: '0.75rem' }}>
            <label htmlFor="replay-board-theme">Board Theme</label>
            <select
              id="replay-board-theme"
              value={boardTheme}
              onChange={(event) => setBoardTheme(event.target.value)}
            >
              {Object.entries(BOARD_THEMES).map(([themeKey, themeConfig]) => (
                <option key={themeKey} value={themeKey}>
                  {themeConfig.label}
                </option>
              ))}
            </select>
          </div>

          <div className="move-list-scroll">
            <table className="table move-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>White</th>
                  <th>Black</th>
                </tr>
              </thead>
              <tbody>
                {movePairs.map((pair) => (
                  <tr key={pair.moveNumber}>
                    <td className="muted">{pair.moveNumber}.</td>
                    <td>
                      <button
                        type="button"
                        className={`replay-move-btn ${
                          plyIndex === pair.whitePly ? 'replay-move-active' : ''
                        }`}
                        onClick={() => {
                          setIsAutoPlaying(false)
                          setPlyIndex(pair.whitePly)
                        }}
                      >
                        {pair.whiteMove.notation}
                      </button>
                    </td>
                    <td>
                      {pair.blackMove && (
                        <button
                          type="button"
                          className={`replay-move-btn ${
                            plyIndex === pair.blackPly ? 'replay-move-active' : ''
                          }`}
                          onClick={() => {
                            setIsAutoPlaying(false)
                            setPlyIndex(pair.blackPly)
                          }}
                        >
                          {pair.blackMove.notation}
                        </button>
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  )
}
