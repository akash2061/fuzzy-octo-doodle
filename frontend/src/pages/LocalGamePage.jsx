import { useCallback, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { GAME_RESULT, GAME_STATUS, MILLISECONDS_PER_SECOND } from '../app/constants'
import { ROUTES } from '../app/routes'
import ChessBoard from '../components/ChessBoard'
import GameClock from '../components/GameClock'
import MoveListPanel from '../components/MoveListPanel'
import PromotionModal from '../components/PromotionModal'
import { BOARD_THEMES, DEFAULT_BOARD_THEME } from '../features/chess/boardThemes'
import { isPromotionMove, parseFenBoard, STARTING_FEN } from '../features/chess/fenUtils'
import { formatOutcomeLabel } from '../features/chess/gameFormatters'
import { applyLocalMove, getLocalLegalMoves } from '../features/chess/localChessRules'

const LOCAL_TIME_CONTROLS = [
  { label: 'No Clock', initialSeconds: 0, incrementSeconds: 0 },
  { label: '3 + 2 Blitz', initialSeconds: 180, incrementSeconds: 2 },
  { label: '10 + 0 Rapid', initialSeconds: 600, incrementSeconds: 0 },
]

function createInitialLocalState(timeControl) {
  const initialMs = timeControl.initialSeconds * MILLISECONDS_PER_SECOND
  return {
    fen: STARTING_FEN,
    uciHistory: [],
    turn: 'WHITE',
    isCheck: false,
    legalMoves: getLocalLegalMoves(STARTING_FEN).map((move) => move.uci),
    moves: [],
    lastMoveUci: '',
    status: GAME_STATUS.ACTIVE,
    result: GAME_RESULT.ONGOING,
    termination: 'NONE',
    whiteTimeRemainingMs: initialMs,
    blackTimeRemainingMs: initialMs,
    incrementSeconds: timeControl.incrementSeconds,
    hasClock: timeControl.initialSeconds > 0,
    turnStartedAtMs: Date.now(),
  }
}

export default function LocalGamePage() {
  const [selectedControl, setSelectedControl] = useState(LOCAL_TIME_CONTROLS[1])
  const [gameState, setGameState] = useState(() => createInitialLocalState(LOCAL_TIME_CONTROLS[1]))
  const [flipped, setFlipped] = useState(false)
  const [boardTheme, setBoardTheme] = useState(DEFAULT_BOARD_THEME)
  const [pendingPromotion, setPendingPromotion] = useState(null)

  const board = useMemo(() => parseFenBoard(gameState.fen), [gameState.fen])

  const resetGame = (timeControl = selectedControl) => {
    setSelectedControl(timeControl)
    setPendingPromotion(null)
    setGameState(createInitialLocalState(timeControl))
  }

  const executeMove = useCallback((fromSquare, toSquare, promotion = '') => {
    setGameState((previous) => {
      if (previous.status !== 'ACTIVE') {
        return previous
      }
      const uciMove = `${fromSquare}${toSquare}${promotion}`
      const moveOutcome = applyLocalMove(previous.fen, uciMove, previous.uciHistory)
      if (!moveOutcome) {
        return previous
      }

      const nowMs = Date.now()
      const elapsedMs = previous.hasClock ? Math.max(0, nowMs - previous.turnStartedAtMs) : 0
      const incrementMs =
        moveOutcome.result === GAME_RESULT.ONGOING
          ? previous.incrementSeconds * MILLISECONDS_PER_SECOND
          : 0
      const nextWhiteMs =
        previous.turn === 'WHITE'
          ? Math.max(0, previous.whiteTimeRemainingMs - elapsedMs) + incrementMs
          : previous.whiteTimeRemainingMs
      const nextBlackMs =
        previous.turn === 'BLACK'
          ? Math.max(0, previous.blackTimeRemainingMs - elapsedMs) + incrementMs
          : previous.blackTimeRemainingMs

      return {
        ...previous,
        fen: moveOutcome.fenAfter,
        uciHistory: [...previous.uciHistory, moveOutcome.uci],
        turn: moveOutcome.nextTurn,
        isCheck: moveOutcome.isCheck,
        legalMoves: moveOutcome.result === 'ONGOING' ? moveOutcome.legalMoves : [],
        moves: [
          ...previous.moves,
          { move_number: previous.moves.length + 1, notation: moveOutcome.san },
        ],
        lastMoveUci: moveOutcome.uci,
        status: moveOutcome.result === 'ONGOING' ? 'ACTIVE' : 'COMPLETED',
        result: moveOutcome.result,
        termination: moveOutcome.termination,
        whiteTimeRemainingMs: nextWhiteMs,
        blackTimeRemainingMs: nextBlackMs,
        turnStartedAtMs: nowMs,
      }
    })
  }, [])

  const handleMoveAttempt = (fromSquare, toSquare) => {
    if (gameState.status !== 'ACTIVE') {
      return
    }
    if (isPromotionMove(board, fromSquare, toSquare)) {
      setPendingPromotion({ fromSquare, toSquare })
      return
    }
    executeMove(fromSquare, toSquare)
  }

  const handleTimeout = useCallback((flaggedColor) => {
    setGameState((previous) => {
      if (previous.status !== 'ACTIVE' || !previous.hasClock) {
        return previous
      }
      return {
        ...previous,
        status: 'COMPLETED',
        result: flaggedColor === 'WHITE' ? 'BLACK_WIN' : 'WHITE_WIN',
        termination: 'TIMEOUT',
        legalMoves: [],
        whiteTimeRemainingMs:
          flaggedColor === 'WHITE' ? 0 : previous.whiteTimeRemainingMs,
        blackTimeRemainingMs:
          flaggedColor === 'BLACK' ? 0 : previous.blackTimeRemainingMs,
      }
    })
  }, [])

  const handleResign = () => {
    setGameState((previous) => ({
      ...previous,
      status: 'COMPLETED',
      result: previous.turn === 'WHITE' ? 'BLACK_WIN' : 'WHITE_WIN',
      termination: 'RESIGNATION',
      legalMoves: [],
    }))
  }

  const handleDraw = () => {
    setGameState((previous) => ({
      ...previous,
      status: 'COMPLETED',
      result: 'DRAW',
      termination: 'DRAW_AGREEMENT',
      legalMoves: [],
    }))
  }

  const topColor = flipped ? 'WHITE' : 'BLACK'
  const bottomColor = flipped ? 'BLACK' : 'WHITE'

  return (
    <div className="game-layout">
      <div className="board-column">
        <div className="player-bar">
          <strong>{topColor === 'WHITE' ? 'Player 1 (White)' : 'Player 2 (Black)'}</strong>
          {gameState.hasClock && (
            <GameClock
              timeRemainingMs={
                topColor === 'WHITE'
                  ? gameState.whiteTimeRemainingMs
                  : gameState.blackTimeRemainingMs
              }
              syncedAtMs={gameState.turnStartedAtMs}
              isRunning={gameState.status === 'ACTIVE' && gameState.turn === topColor}
              onExpire={() => handleTimeout(topColor)}
            />
          )}
        </div>

        <ChessBoard
          fen={gameState.fen}
          legalMoves={gameState.legalMoves}
          lastMoveUci={gameState.lastMoveUci}
          isCheck={gameState.isCheck}
          turn={gameState.turn}
          flipped={flipped}
          interactive={gameState.status === 'ACTIVE'}
          boardTheme={boardTheme}
          onMoveAttempt={handleMoveAttempt}
        />

        <div className="player-bar">
          <strong>{bottomColor === 'WHITE' ? 'Player 1 (White)' : 'Player 2 (Black)'}</strong>
          {gameState.hasClock && (
            <GameClock
              timeRemainingMs={
                bottomColor === 'WHITE'
                  ? gameState.whiteTimeRemainingMs
                  : gameState.blackTimeRemainingMs
              }
              syncedAtMs={gameState.turnStartedAtMs}
              isRunning={gameState.status === 'ACTIVE' && gameState.turn === bottomColor}
              onExpire={() => handleTimeout(bottomColor)}
            />
          )}
        </div>
      </div>

      <div className="side-column">
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Local Two-Player</h3>
          <p className="muted" style={{ fontSize: '0.88rem' }}>
            Guest-friendly pass-and-play game on one device. Not rated and not saved.
          </p>

          <div className="row-actions" style={{ marginBottom: '0.75rem' }}>
            {LOCAL_TIME_CONTROLS.map((control) => (
              <button
                key={control.label}
                type="button"
                className={`btn ${
                  selectedControl.label === control.label ? '' : 'btn-secondary'
                }`}
                onClick={() => resetGame(control)}
              >
                {control.label}
              </button>
            ))}
          </div>

          {gameState.status === GAME_STATUS.COMPLETED && (
            <div className="alert-success">
              <strong>Game Over:</strong>{' '}
              {formatOutcomeLabel(gameState.result, gameState.termination)}
            </div>
          )}

          <div className="form-group" style={{ marginBottom: '0.75rem' }}>
            <label htmlFor="local-board-theme">Board Theme</label>
            <select
              id="local-board-theme"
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

          <div className="row-actions" style={{ marginBottom: '0.75rem' }}>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => setFlipped((previousFlipped) => !previousFlipped)}
            >
              Flip Board
            </button>
            <button type="button" className="btn btn-secondary" onClick={() => resetGame()}>
              New Game
            </button>
            {gameState.status === 'ACTIVE' && (
              <>
                <button type="button" className="btn btn-secondary" onClick={handleDraw}>
                  Agree Draw
                </button>
                <button type="button" className="btn btn-danger" onClick={handleResign}>
                  Resign ({gameState.turn})
                </button>
              </>
            )}
          </div>

          <MoveListPanel moves={gameState.moves} />

          <div className="row-actions" style={{ marginTop: '1rem' }}>
            <Link to={ROUTES.HOME} className="btn btn-secondary">
              Dashboard
            </Link>
          </div>
        </div>
      </div>

      {pendingPromotion && (
        <PromotionModal
          color={gameState.turn}
          onSelect={(pieceCode) => {
            executeMove(pendingPromotion.fromSquare, pendingPromotion.toSquare, pieceCode)
            setPendingPromotion(null)
          }}
          onCancel={() => setPendingPromotion(null)}
        />
      )}
    </div>
  )
}
