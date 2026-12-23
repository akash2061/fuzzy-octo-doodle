import { useEffect, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import {
  DEFAULT_INCREMENT_SECONDS,
  DEFAULT_INITIAL_SECONDS,
  GAME_STATUS,
} from '../app/constants'
import { gameReplayPath, ROUTES } from '../app/routes'
import ChessBoard from '../components/ChessBoard'
import MoveListPanel from '../components/MoveListPanel'
import PromotionModal from '../components/PromotionModal'
import { useAuth } from '../context/AuthContext'
import { BOARD_THEMES, DEFAULT_BOARD_THEME } from '../features/chess/boardThemes'
import { isPromotionMove, parseFenBoard } from '../features/chess/fenUtils'
import { formatOutcomeLabel } from '../features/chess/gameFormatters'
import { aiApi } from '../services/aiApi'
import { gamesApi } from '../services/gamesApi'

const DEFAULT_DIFFICULTY = 'INTERMEDIATE'
const DEFAULT_COLOR = 'WHITE'

export default function PlayAIPage() {
  const { user } = useAuth()
  const [difficulties, setDifficulties] = useState([])
  const [selectedDifficulty, setSelectedDifficulty] = useState(DEFAULT_DIFFICULTY)
  const [selectedColor, setSelectedColor] = useState(DEFAULT_COLOR)
  const [gameState, setGameState] = useState(null)
  const [boardTheme, setBoardTheme] = useState(DEFAULT_BOARD_THEME)
  const [pendingPromotion, setPendingPromotion] = useState(null)
  const [isThinking, setIsThinking] = useState(false)
  const [errorMessage, setErrorMessage] = useState('')

  useEffect(() => {
    aiApi
      .fetchDifficulties()
      .then(setDifficulties)
      .catch((error) => setErrorMessage(error.message))
  }, [])

  const board = useMemo(
    () => (gameState ? parseFenBoard(gameState.current_fen) : null),
    [gameState]
  )

  const handleStartGame = async () => {
    setErrorMessage('')
    setPendingPromotion(null)
    setIsThinking(true)
    try {
      const createdGame = await aiApi.createGame({
        difficulty: selectedDifficulty,
        player_color: selectedColor,
        time_control: {
          initial_seconds: DEFAULT_INITIAL_SECONDS,
          increment_seconds: DEFAULT_INCREMENT_SECONDS,
        },
      })
      setGameState(createdGame)
    } catch (error) {
      setErrorMessage(error.message)
    } finally {
      setIsThinking(false)
    }
  }

  const submitMove = async (fromSquare, toSquare, promotion = '') => {
    if (!gameState || isThinking) {
      return
    }
    const uciMove = `${fromSquare}${toSquare}${promotion}`
    setErrorMessage('')
    setIsThinking(true)
    try {
      if (gameState.is_guest) {
        const nextGuestState = await aiApi.submitGuestMove({
          fen: gameState.current_fen,
          uci: uciMove,
          difficulty: gameState.difficulty,
          player_color: gameState.player_color,
          move_history_uci: gameState.move_history_uci || [],
        })
        setGameState((previous) => ({
          ...previous,
          ...nextGuestState,
          moves: [...(previous.moves || []), ...(nextGuestState.appended_moves || [])],
        }))
      } else {
        const nextSavedState = await aiApi.submitMove(gameState.game_id, { uci: uciMove })
        setGameState(nextSavedState)
      }
    } catch (error) {
      setErrorMessage(error.message)
    } finally {
      setIsThinking(false)
    }
  }

  const handleMoveAttempt = (fromSquare, toSquare) => {
    if (!gameState || gameState.status !== GAME_STATUS.ACTIVE || !board) {
      return
    }
    if (isPromotionMove(board, fromSquare, toSquare)) {
      setPendingPromotion({ fromSquare, toSquare })
      return
    }
    submitMove(fromSquare, toSquare)
  }

  const handleResign = async () => {
    if (!gameState) {
      return
    }
    if (gameState.is_guest) {
      setGameState((previous) => ({
        ...previous,
        status: GAME_STATUS.COMPLETED,
        result: previous.player_color === 'WHITE' ? 'BLACK_WIN' : 'WHITE_WIN',
        termination: 'RESIGNATION',
        legal_moves: [],
      }))
      return
    }
    try {
      const resignedState = await aiApi.resignGame(gameState.game_id)
      setGameState(resignedState)
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  if (!gameState) {
    return (
      <div className="card" style={{ maxWidth: 640, margin: '0 auto' }}>
        <h2 style={{ marginTop: 0 }}>Play Against Computer</h2>
        <p className="muted">
          Practice against the AI opponent at your chosen difficulty.
          {!user && (
            <>
              {' '}
              Guests may play <strong>Beginner</strong> and <strong>Intermediate</strong> only (not saved or rated).{' '}
              <Link to={ROUTES.AUTH}>Sign in</Link> to unlock Advanced, Master, and saved history.
            </>
          )}
        </p>

        {errorMessage && <div className="alert-error">{errorMessage}</div>}

        <div className="form-group">
          <label>Difficulty</label>
          <div className="preset-grid">
            {difficulties.map((difficulty) => {
              const isLocked = !user && !difficulty.guest_allowed
              const isSelected = selectedDifficulty === difficulty.key
              return (
                <button
                  key={difficulty.key}
                  type="button"
                  disabled={isLocked}
                  className={`preset-btn ${isSelected ? 'preset-btn-selected' : ''}`}
                  onClick={() => setSelectedDifficulty(difficulty.key)}
                >
                  <span className="preset-label">{difficulty.label}</span>
                  {isLocked && <span className="preset-category">Members</span>}
                </button>
              )
            })}
          </div>
        </div>

        <div className="form-group">
          <label>Play As</label>
          <div className="row-actions">
            {['WHITE', 'BLACK'].map((colorOption) => (
              <button
                key={colorOption}
                type="button"
                className={`btn ${selectedColor === colorOption ? '' : 'btn-secondary'}`}
                onClick={() => setSelectedColor(colorOption)}
              >
                {colorOption === 'WHITE' ? 'White' : 'Black'}
              </button>
            ))}
          </div>
        </div>

        <button
          type="button"
          className="btn"
          style={{ width: '100%' }}
          disabled={isThinking}
          onClick={handleStartGame}
        >
          {isThinking ? 'Starting...' : 'Start AI Game'}
        </button>
      </div>
    )
  }

  const isGameActive = gameState.status === GAME_STATUS.ACTIVE
  const isFlipped = gameState.player_color === 'BLACK'

  return (
    <div className="game-layout">
      <div className="board-column">
        <div className="player-bar">
          <strong>
            {gameState.ai_opponent_name || 'Computer AI'} ({gameState.difficulty})
          </strong>
          <span className="badge">{gameState.engine_name}</span>
        </div>

        <ChessBoard
          fen={gameState.current_fen}
          legalMoves={gameState.legal_moves}
          lastMoveUci={gameState.last_move_uci}
          isCheck={gameState.is_check}
          turn={gameState.turn}
          flipped={isFlipped}
          interactive={isGameActive && !isThinking}
          allowedColor={gameState.player_color}
          boardTheme={boardTheme}
          onMoveAttempt={handleMoveAttempt}
        />

        <div className="player-bar">
          <strong>{user ? user.username : 'Guest'}</strong>
          <span className="badge">{gameState.saved ? 'UNRATED · SAVED' : 'GUEST · UNSAVED'}</span>
        </div>
      </div>

      <div className="side-column">
        <div className="card">
          <div className="section-header" style={{ marginBottom: '0.5rem' }}>
            <h3 style={{ margin: 0 }}>vs Computer</h3>
            <span className="badge">{isThinking ? 'Thinking...' : gameState.status}</span>
          </div>

          {errorMessage && <div className="alert-error">{errorMessage}</div>}

          {gameState.status === GAME_STATUS.COMPLETED && (
            <div className="alert-success">
              <strong>Game Over:</strong>{' '}
              {formatOutcomeLabel(gameState.result, gameState.termination)}
            </div>
          )}

          <div className="row-actions" style={{ marginBottom: '0.75rem' }}>
            <button
              type="button"
              className="btn btn-secondary"
              disabled={isThinking}
              onClick={handleStartGame}
            >
              Restart
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setGameState(null)}
            >
              Change Settings
            </button>
            {isGameActive && (
              <button
                type="button"
                className="btn btn-danger"
                disabled={isThinking}
                onClick={handleResign}
              >
                Resign
              </button>
            )}
          </div>

          {gameState.saved && gameState.status === GAME_STATUS.COMPLETED && (
            <div className="row-actions" style={{ marginBottom: '0.75rem' }}>
              <Link to={gameReplayPath(gameState.game_id)} className="btn">
                Replay / Share
              </Link>
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => gamesApi.downloadGamePgn(gameState.game_id)}
              >
                Download PGN
              </button>
            </div>
          )}

          <div className="form-group" style={{ marginBottom: '0.75rem' }}>
            <label htmlFor="ai-board-theme">Board Theme</label>
            <select
              id="ai-board-theme"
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

          <MoveListPanel moves={gameState.moves} />
        </div>
      </div>

      {pendingPromotion && (
        <PromotionModal
          color={gameState.player_color}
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
