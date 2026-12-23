import { useCallback, useEffect, useMemo, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import {
  CLIPBOARD_FEEDBACK_MS,
  DEFAULT_RECONNECT_TIMEOUT_SECONDS,
  GAME_STATUS,
  MILLISECONDS_PER_SECOND,
} from '../app/constants'
import { gameReplayPath, ROUTES } from '../app/routes'
import ChessBoard from '../components/ChessBoard'
import GameClock from '../components/GameClock'
import MoveListPanel from '../components/MoveListPanel'
import PromotionModal from '../components/PromotionModal'
import { useAuth } from '../context/AuthContext'
import { BOARD_THEMES, DEFAULT_BOARD_THEME } from '../features/chess/boardThemes'
import { isPromotionMove, parseFenBoard } from '../features/chess/fenUtils'
import { formatOutcomeLabel, formatTimeControl } from '../features/chess/gameFormatters'
import { useGameSocket } from '../hooks/useGameSocket'
import { gamesApi } from '../services/gamesApi'

function secondsRemainingBeforeForfeit(disconnectedAtIso, timeoutSeconds, currentTimeMs) {
  if (!disconnectedAtIso) {
    return null
  }
  const elapsedSeconds =
    (currentTimeMs - new Date(disconnectedAtIso).getTime()) / MILLISECONDS_PER_SECOND
  return Math.max(0, Math.ceil(timeoutSeconds - elapsedSeconds))
}

export default function GameRoomPage() {
  const { gameId } = useParams()
  const { user } = useAuth()

  const [gameState, setGameState] = useState(null)
  const [syncedAtMs, setSyncedAtMs] = useState(Date.now())
  const [errorMessage, setErrorMessage] = useState('')
  const [statusNotice, setStatusNotice] = useState('')
  const [copiedCode, setCopiedCode] = useState(false)
  const [pendingPromotion, setPendingPromotion] = useState(null)
  const [confirmingResign, setConfirmingResign] = useState(false)
  const [boardTheme, setBoardTheme] = useState(DEFAULT_BOARD_THEME)
  const [tickNowMs, setTickNowMs] = useState(Date.now())

  const applyAuthoritativeState = useCallback((nextState) => {
    setGameState(nextState)
    setSyncedAtMs(Date.now())
    setErrorMessage('')
    setPendingPromotion(null)
  }, [])

  const applyClockUpdate = useCallback((clockData) => {
    setGameState((previous) => {
      if (!previous) {
        return previous
      }
      return {
        ...previous,
        white_time_remaining_ms: clockData.white_time_remaining_ms,
        black_time_remaining_ms: clockData.black_time_remaining_ms,
        turn: clockData.active_turn,
      }
    })
    setSyncedAtMs(Date.now())
  }, [])

  const handlePlayerStatus = useCallback((statusPayload) => {
    setGameState((previous) => {
      if (!previous) {
        return previous
      }
      const field =
        statusPayload.color === 'WHITE' ? 'white_disconnected_at' : 'black_disconnected_at'
      return {
        ...previous,
        [field]: statusPayload.connected ? null : statusPayload.disconnected_at || new Date().toISOString(),
      }
    })
    setStatusNotice(
      statusPayload.connected
        ? `${statusPayload.username} connected.`
        : `${statusPayload.username} disconnected. Waiting up to 60 seconds to reconnect.`
    )
  }, [])

  const handleSocketError = useCallback((errorPayload) => {
    setErrorMessage(errorPayload.message || 'Move or action rejected by server.')
  }, [])

  useEffect(() => {
    let active = true
    gamesApi
      .fetchGame(gameId)
      .then((initialGame) => {
        if (active) {
          applyAuthoritativeState(initialGame)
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
  }, [gameId, applyAuthoritativeState])

  const { connectionStatus, sendMove, sendResign, sendDrawAction, requestClockSync } = useGameSocket({
    gameId,
    enabled: Boolean(gameId && user),
    onState: applyAuthoritativeState,
    onClock: applyClockUpdate,
    onPlayerStatus: handlePlayerStatus,
    onError: handleSocketError,
  })

  const isGameActive = gameState?.status === GAME_STATUS.ACTIVE
  const anyDisconnected = Boolean(
    isGameActive && (gameState?.white_disconnected_at || gameState?.black_disconnected_at)
  )

  useEffect(() => {
    if (!anyDisconnected) {
      return undefined
    }
    const intervalId = window.setInterval(() => {
      setTickNowMs(Date.now())
    }, 1000)
    return () => window.clearInterval(intervalId)
  }, [anyDisconnected])

  const board = useMemo(
    () => (gameState ? parseFenBoard(gameState.current_fen) : null),
    [gameState]
  )

  if (!gameState) {
    return (
      <div className="card">
        {errorMessage ? (
          <>
            <div className="alert-error">{errorMessage}</div>
            <Link to={ROUTES.PLAY} className="btn btn-secondary">
              Back to Play Lobby
            </Link>
          </>
        ) : (
          <p className="muted">Loading game...</p>
        )}
      </div>
    )
  }

  const playerColor =
    user?.id === gameState.white_player?.id
      ? 'WHITE'
      : user?.id === gameState.black_player?.id
        ? 'BLACK'
        : null
  const isFlipped = playerColor === 'BLACK'
  const topColor = isFlipped ? 'WHITE' : 'BLACK'
  const bottomColor = isFlipped ? 'BLACK' : 'WHITE'
  const topPlayer = topColor === 'WHITE' ? gameState.white_player : gameState.black_player
  const bottomPlayer = bottomColor === 'WHITE' ? gameState.white_player : gameState.black_player
  const topRemainingMs =
    topColor === 'WHITE'
      ? gameState.white_time_remaining_ms
      : gameState.black_time_remaining_ms
  const bottomRemainingMs =
    bottomColor === 'WHITE'
      ? gameState.white_time_remaining_ms
      : gameState.black_time_remaining_ms
  const opponentDisconnectedAt =
    playerColor === 'WHITE' ? gameState.black_disconnected_at : gameState.white_disconnected_at
  const forfeitCountdown = secondsRemainingBeforeForfeit(
    opponentDisconnectedAt,
    gameState.reconnect_timeout_seconds || DEFAULT_RECONNECT_TIMEOUT_SECONDS,
    tickNowMs
  )

  const pendingDrawOfferFromOpponent =
    isGameActive &&
    gameState.draw_offered_by_id !== null &&
    gameState.draw_offered_by_id !== user?.id
  const pendingDrawOfferFromMe =
    isGameActive && gameState.draw_offered_by_id === user?.id

  const submitMoveToServer = (fromSquare, toSquare, promotion = '') => {
    const movePayload = {
      uci: `${fromSquare}${toSquare}${promotion}`,
      move_number: gameState.move_count,
    }
    const sent = sendMove(movePayload)
    if (!sent) {
      setErrorMessage('WebSocket disconnected. Reconnecting to server...')
    }
  }

  const handleMoveAttempt = (fromSquare, toSquare) => {
    if (!isGameActive || !board) {
      return
    }
    if (isPromotionMove(board, fromSquare, toSquare)) {
      setPendingPromotion({ fromSquare, toSquare })
      return
    }
    submitMoveToServer(fromSquare, toSquare)
  }

  const handleCopyRoomCode = async () => {
    if (!gameState.room_code) {
      return
    }
    try {
      await navigator.clipboard.writeText(gameState.room_code)
      setCopiedCode(true)
      window.setTimeout(() => setCopiedCode(false), CLIPBOARD_FEEDBACK_MS)
    } catch {
      setStatusNotice(`Room code: ${gameState.room_code}`)
    }
  }

  const handleResign = async () => {
    setConfirmingResign(false)
    if (sendResign()) {
      return
    }
    try {
      const updated = await gamesApi.resignGame(gameId)
      applyAuthoritativeState(updated)
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  const handleDrawAction = async (action) => {
    if (sendDrawAction(action)) {
      return
    }
    try {
      const updated = await gamesApi.sendDrawAction(gameId, action)
      applyAuthoritativeState(updated)
    } catch (error) {
      setErrorMessage(error.message)
    }
  }

  const handleClockExpire = () => {
    if (!requestClockSync()) {
      gamesApi.checkTimeout(gameId).then(applyAuthoritativeState).catch(() => {})
    }
  }

  return (
    <div className="game-layout">
      <div className="board-column">
        <div className="player-bar">
          <div>
            <strong>{topPlayer?.username || 'Waiting for opponent...'}</strong>{' '}
            {topPlayer && <span className="muted">({topPlayer.rating})</span>}
          </div>
          <GameClock
            timeRemainingMs={topRemainingMs}
            syncedAtMs={syncedAtMs}
            isRunning={isGameActive && gameState.turn === topColor}
            onExpire={handleClockExpire}
          />
        </div>

        <ChessBoard
          fen={gameState.current_fen}
          legalMoves={gameState.legal_moves}
          lastMoveUci={gameState.last_move_uci}
          isCheck={gameState.is_check}
          turn={gameState.turn}
          flipped={isFlipped}
          interactive={isGameActive && Boolean(playerColor)}
          allowedColor={playerColor}
          boardTheme={boardTheme}
          onMoveAttempt={handleMoveAttempt}
        />

        <div className="player-bar">
          <div>
            <strong>{bottomPlayer?.username || 'Waiting for opponent...'}</strong>{' '}
            {bottomPlayer && <span className="muted">({bottomPlayer.rating})</span>}
          </div>
          <GameClock
            timeRemainingMs={bottomRemainingMs}
            syncedAtMs={syncedAtMs}
            isRunning={isGameActive && gameState.turn === bottomColor}
            onExpire={handleClockExpire}
          />
        </div>
      </div>

      <div className="side-column">
        <div className="card">
          <div className="section-header" style={{ marginBottom: '0.5rem' }}>
            <h3 style={{ margin: 0 }}>
              {formatTimeControl(
                gameState.time_control_category,
                gameState.initial_seconds,
                gameState.increment_seconds
              )}
            </h3>
            <div className="row-actions" style={{ alignItems: 'center' }}>
              <span className={`badge ${gameState.is_rated ? 'badge-active' : ''}`}>
                {gameState.is_rated ? 'RATED' : 'CASUAL'}
              </span>
              <span
                className={`badge ${
                  connectionStatus === 'connected' ? 'badge-active' : 'badge-suspended'
                }`}
              >
                {connectionStatus}
              </span>
            </div>
          </div>

          {gameState.status === GAME_STATUS.WAITING && gameState.room_code && (
            <div className="room-code-box">
              <div>
                <div className="muted" style={{ fontSize: '0.82rem' }}>
                  Share this room code with your friend:
                </div>
                <div className="room-code-value">{gameState.room_code}</div>
              </div>
              <button type="button" className="btn btn-secondary" onClick={handleCopyRoomCode}>
                {copiedCode ? 'Copied!' : 'Copy'}
              </button>
            </div>
          )}

          {forfeitCountdown !== null && (
            <div className="alert-error" style={{ marginBottom: '0.75rem' }}>
              Opponent disconnected — forfeit in {forfeitCountdown}s if they do not reconnect.
            </div>
          )}

          {errorMessage && <div className="alert-error">{errorMessage}</div>}
          {statusNotice && !errorMessage && (
            <div className="alert-success">{statusNotice}</div>
          )}

          {gameState.status === GAME_STATUS.COMPLETED && (
            <div className="alert-success">
              <strong>Game Over:</strong>{' '}
              {formatOutcomeLabel(gameState.result, gameState.termination)}
            </div>
          )}

          {isGameActive && (
            <p className="muted" style={{ margin: '0.25rem 0 0.75rem 0' }}>
              Turn: <strong>{gameState.turn}</strong>
              {gameState.is_check ? ' · CHECK' : ''}
              {playerColor ? ` · You play ${playerColor}` : ''}
            </p>
          )}

          {pendingDrawOfferFromOpponent && (
            <div className="draw-banner">
              <span>Opponent offered a draw.</span>
              <div className="row-actions">
                <button
                  type="button"
                  className="btn"
                  onClick={() => handleDrawAction('ACCEPT')}
                >
                  Accept
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => handleDrawAction('DECLINE')}
                >
                  Decline
                </button>
              </div>
            </div>
          )}

          {isGameActive && (
            <div className="row-actions" style={{ marginBottom: '0.75rem' }}>
              {!pendingDrawOfferFromOpponent && (
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={pendingDrawOfferFromMe}
                  onClick={() => handleDrawAction('OFFER')}
                >
                  {pendingDrawOfferFromMe ? 'Draw Offered' : 'Offer Draw'}
                </button>
              )}
              {confirmingResign ? (
                <>
                  <button type="button" className="btn btn-danger" onClick={handleResign}>
                    Confirm Resign
                  </button>
                  <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={() => setConfirmingResign(false)}
                  >
                    Cancel
                  </button>
                </>
              ) : (
                <button
                  type="button"
                  className="btn btn-danger"
                  onClick={() => setConfirmingResign(true)}
                >
                  Resign
                </button>
              )}
            </div>
          )}

          <div className="form-group" style={{ marginBottom: '0.75rem' }}>
            <label htmlFor="online-board-theme">Board Theme</label>
            <select
              id="online-board-theme"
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

          <div className="row-actions" style={{ marginTop: '1rem' }}>
            {gameState.status === GAME_STATUS.COMPLETED && (
              <>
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
              </>
            )}
            <Link to={ROUTES.PLAY} className="btn btn-secondary">
              Back to Lobby
            </Link>
          </div>
        </div>
      </div>

      {pendingPromotion && (
        <PromotionModal
          color={playerColor || gameState.turn}
          onSelect={(pieceCode) => {
            submitMoveToServer(pendingPromotion.fromSquare, pendingPromotion.toSquare, pieceCode)
            setPendingPromotion(null)
          }}
          onCancel={() => setPendingPromotion(null)}
        />
      )}
    </div>
  )
}
