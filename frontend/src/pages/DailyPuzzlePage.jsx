import { useCallback, useEffect, useMemo, useState } from 'react'
import ChessBoard from '../components/ChessBoard'
import PromotionModal from '../components/PromotionModal'
import { useAuth } from '../context/AuthContext'
import { BOARD_THEMES, DEFAULT_BOARD_THEME } from '../features/chess/boardThemes'
import { isPromotionMove, parseFenBoard } from '../features/chess/fenUtils'
import { puzzlesApi } from '../services/puzzlesApi'

export default function DailyPuzzlePage() {
  const { user } = useAuth()
  const [puzzle, setPuzzle] = useState(null)
  const [attemptResult, setAttemptResult] = useState(null)
  const [showHint, setShowHint] = useState(false)
  const [boardTheme, setBoardTheme] = useState(DEFAULT_BOARD_THEME)
  const [pendingPromotion, setPendingPromotion] = useState(null)
  const [lastMoveUci, setLastMoveUci] = useState('')
  const [history, setHistory] = useState({ solved_count: 0, attempts: [] })
  const [errorMessage, setErrorMessage] = useState('')

  const loadPuzzle = useCallback(async () => {
    try {
      const dailyPuzzle = await puzzlesApi.fetchDailyPuzzle()
      setPuzzle(dailyPuzzle)
      if (user) {
        const puzzleHistory = await puzzlesApi.fetchHistory()
        setHistory(puzzleHistory)
      }
    } catch (error) {
      setErrorMessage(error.message)
    }
  }, [user])

  useEffect(() => {
    loadPuzzle()
  }, [loadPuzzle])

  const board = useMemo(
    () => (puzzle ? parseFenBoard(puzzle.fen) : null),
    [puzzle]
  )

  const submitMove = async (fromSquare, toSquare, promotion = '') => {
    if (!puzzle) {
      return
    }
    const uciMove = `${fromSquare}${toSquare}${promotion}`
    setLastMoveUci(uciMove)
    setErrorMessage('')
    try {
      const result = await puzzlesApi.submitAttempt(puzzle.id, uciMove)
      setAttemptResult(result)
      if (result.correct) {
        setPuzzle((previous) => ({ ...previous, solved_by_me: true }))
      }
      if (user) {
        const updatedHistory = await puzzlesApi.fetchHistory()
        setHistory(updatedHistory)
      }
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  const handleMoveAttempt = (fromSquare, toSquare) => {
    if (!puzzle || !board) {
      return
    }
    if (isPromotionMove(board, fromSquare, toSquare)) {
      setPendingPromotion({ fromSquare, toSquare })
      return
    }
    submitMove(fromSquare, toSquare)
  }

  if (!puzzle) {
    return (
      <div className="card">
        {errorMessage ? (
          <div className="alert-error">{errorMessage}</div>
        ) : (
          <p className="muted">Loading daily puzzle...</p>
        )}
      </div>
    )
  }

  return (
    <div>
      <div className="game-layout">
        <div className="board-column">
          <div className="player-bar">
            <strong>{puzzle.title}</strong>
            <span className="badge">{puzzle.difficulty}</span>
          </div>

          <ChessBoard
            fen={puzzle.fen}
            legalMoves={attemptResult?.correct ? [] : puzzle.legal_moves}
            lastMoveUci={lastMoveUci}
            turn={puzzle.turn}
            flipped={puzzle.turn === 'BLACK'}
            interactive={!attemptResult?.correct}
            allowedColor={puzzle.turn}
            boardTheme={boardTheme}
            onMoveAttempt={handleMoveAttempt}
          />
        </div>

        <div className="side-column">
          <div className="card">
            <div className="section-header" style={{ marginBottom: '0.5rem' }}>
              <h3 style={{ margin: 0 }}>Daily Puzzle</h3>
              {puzzle.solved_by_me && <span className="badge badge-active">SOLVED</span>}
            </div>
            <p className="muted" style={{ marginTop: 0 }}>
              {puzzle.puzzle_date} · Theme: <strong>{puzzle.theme}</strong> · {puzzle.turn} to move
            </p>

            {errorMessage && <div className="alert-error">{errorMessage}</div>}

            {attemptResult && (
              <div className={attemptResult.correct ? 'alert-success' : 'alert-error'}>
                {attemptResult.message}
              </div>
            )}

            {showHint && (
              <div className="card" style={{ background: 'var(--bg)', marginBottom: '0.75rem' }}>
                <strong>Hint:</strong> {puzzle.hint}
              </div>
            )}

            <div className="row-actions" style={{ marginBottom: '0.75rem' }}>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => setShowHint((visible) => !visible)}
              >
                {showHint ? 'Hide Hint' : 'Show Hint'}
              </button>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => {
                  setAttemptResult(null)
                  setLastMoveUci('')
                }}
              >
                Reset
              </button>
            </div>

            <div className="form-group" style={{ marginBottom: 0 }}>
              <label htmlFor="puzzle-board-theme">Board Theme</label>
              <select
                id="puzzle-board-theme"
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
          </div>

          {user && (
            <div className="card">
              <h3 style={{ marginTop: 0 }}>My Puzzle History</h3>
              <p className="muted" style={{ marginTop: 0 }}>
                Total Solved: <strong>{history.solved_count}</strong>
              </p>
              {history.attempts.length === 0 ? (
                <p className="muted" style={{ marginBottom: 0 }}>
                  No attempts recorded yet.
                </p>
              ) : (
                <table className="table">
                  <thead>
                    <tr>
                      <th>Puzzle</th>
                      <th>Move</th>
                      <th>Result</th>
                    </tr>
                  </thead>
                  <tbody>
                    {history.attempts.slice(0, 8).map((attempt) => (
                      <tr key={attempt.id}>
                        <td>{attempt.puzzle_title}</td>
                        <td>{attempt.submitted_moves.join(', ')}</td>
                        <td>
                          <span
                            className={`badge ${
                              attempt.is_correct ? 'badge-active' : 'badge-suspended'
                            }`}
                          >
                            {attempt.is_correct ? 'SOLVED' : 'RETRY'}
                          </span>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              )}
            </div>
          )}
        </div>
      </div>

      {pendingPromotion && (
        <PromotionModal
          color={puzzle.turn}
          onSelect={(pieceCode) => {
            submitMove(pendingPromotion.fromSquare, pendingPromotion.toSquare, pieceCode)
            setPendingPromotion(null)
          }}
          onCancel={() => setPendingPromotion(null)}
        />
      )}
    </div>
  )
}
