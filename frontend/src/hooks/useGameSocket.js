import { useCallback, useEffect, useRef, useState } from 'react'
import { getStoredToken } from '../services/api'
import { WS_ENDPOINTS } from '../services/endpoints'

const MAX_RECONNECT_DELAY_MS = 15000
const INITIAL_RECONNECT_DELAY_MS = 1000
const BACKOFF_MULTIPLIER = 2

const WS_CLOSE_UNAUTHORIZED = 4401
const WS_CLOSE_FORBIDDEN = 4403
const WS_CLOSE_NOT_FOUND = 4404
const TERMINAL_CLOSE_CODES = new Set([
  WS_CLOSE_UNAUTHORIZED,
  WS_CLOSE_FORBIDDEN,
  WS_CLOSE_NOT_FOUND,
])

const CONNECTION_STATUS = {
  DISCONNECTED: 'disconnected',
  CONNECTING: 'connecting',
  RECONNECTING: 'reconnecting',
  CONNECTED: 'connected',
  UNAUTHORIZED: 'unauthorized',
}

const WS_EVENTS = {
  MOVE: 'game.move',
  RESIGN: 'game.resign',
  DRAW: 'game.draw',
  CLOCK: 'game.clock',
  RECONNECT: 'game.reconnect',
  STATE: 'game.state',
  ERROR: 'game.error',
  PLAYER_STATUS: 'game.player_status',
}

function calculateReconnectDelayMs(attemptCount) {
  return Math.min(
    INITIAL_RECONNECT_DELAY_MS * BACKOFF_MULTIPLIER ** attemptCount,
    MAX_RECONNECT_DELAY_MS
  )
}

function parseInboundMessage(rawData) {
  try {
    const parsedMessage = JSON.parse(rawData)
    if (!parsedMessage || typeof parsedMessage !== 'object') {
      return null
    }
    return parsedMessage
  } catch {
    return null
  }
}

export function useGameSocket({ gameId, enabled = true, onState, onClock, onPlayerStatus, onError }) {
  const [connectionStatus, setConnectionStatus] = useState(CONNECTION_STATUS.DISCONNECTED)
  const socketRef = useRef(null)
  const reconnectTimerRef = useRef(null)
  const reconnectAttemptRef = useRef(0)
  const unmountedRef = useRef(false)
  const callbacksRef = useRef({ onState, onClock, onPlayerStatus, onError })

  useEffect(() => {
    callbacksRef.current = { onState, onClock, onPlayerStatus, onError }
  }, [onState, onClock, onPlayerStatus, onError])

  const sendEvent = useCallback((eventName, eventPayload = {}) => {
    const activeSocket = socketRef.current
    if (!activeSocket || activeSocket.readyState !== WebSocket.OPEN) {
      return false
    }
    activeSocket.send(JSON.stringify({ event: eventName, data: eventPayload }))
    return true
  }, [])

  useEffect(() => {
    if (!enabled || !gameId) {
      return undefined
    }

    unmountedRef.current = false
    const accessToken = getStoredToken()
    if (!accessToken) {
      setConnectionStatus(CONNECTION_STATUS.UNAUTHORIZED)
      return undefined
    }

    const inboundHandlers = {
      [WS_EVENTS.STATE]: (payload) => callbacksRef.current.onState?.(payload),
      [WS_EVENTS.CLOCK]: (payload) => callbacksRef.current.onClock?.(payload),
      [WS_EVENTS.PLAYER_STATUS]: (payload) => callbacksRef.current.onPlayerStatus?.(payload),
      [WS_EVENTS.ERROR]: (payload) => callbacksRef.current.onError?.(payload),
    }

    const scheduleReconnect = () => {
      const delayMs = calculateReconnectDelayMs(reconnectAttemptRef.current)
      reconnectAttemptRef.current += 1
      reconnectTimerRef.current = window.setTimeout(openSocket, delayMs)
    }

    const openSocket = () => {
      if (unmountedRef.current) {
        return
      }
      const isReconnectAttempt = reconnectAttemptRef.current > 0
      setConnectionStatus(
        isReconnectAttempt ? CONNECTION_STATUS.RECONNECTING : CONNECTION_STATUS.CONNECTING
      )

      const socket = new WebSocket(WS_ENDPOINTS.GAME(gameId, accessToken))
      socketRef.current = socket

      socket.onopen = () => {
        const shouldResync = reconnectAttemptRef.current > 0
        reconnectAttemptRef.current = 0
        setConnectionStatus(CONNECTION_STATUS.CONNECTED)
        if (shouldResync) {
          socket.send(JSON.stringify({ event: WS_EVENTS.RECONNECT, data: {} }))
        }
      }

      socket.onmessage = (messageEvent) => {
        const message = parseInboundMessage(messageEvent.data)
        if (!message) {
          return
        }
        const eventHandler = inboundHandlers[message.event]
        eventHandler?.(message.data)
      }

      socket.onclose = (closeEvent) => {
        socketRef.current = null
        if (unmountedRef.current) {
          return
        }
        if (TERMINAL_CLOSE_CODES.has(closeEvent.code)) {
          setConnectionStatus(CONNECTION_STATUS.UNAUTHORIZED)
          return
        }
        setConnectionStatus(CONNECTION_STATUS.DISCONNECTED)
        scheduleReconnect()
      }

      socket.onerror = () => {
        socket.close()
      }
    }

    openSocket()

    return () => {
      unmountedRef.current = true
      if (reconnectTimerRef.current) {
        window.clearTimeout(reconnectTimerRef.current)
      }
      if (socketRef.current) {
        socketRef.current.close()
        socketRef.current = null
      }
    }
  }, [gameId, enabled])

  const sendMove = useCallback(
    (movePayload) => sendEvent(WS_EVENTS.MOVE, movePayload),
    [sendEvent]
  )
  const sendResign = useCallback(() => sendEvent(WS_EVENTS.RESIGN, {}), [sendEvent])
  const sendDrawAction = useCallback(
    (drawAction) => sendEvent(WS_EVENTS.DRAW, { action: drawAction }),
    [sendEvent]
  )
  const requestClockSync = useCallback(() => sendEvent(WS_EVENTS.CLOCK, {}), [sendEvent])

  return {
    connectionStatus,
    sendMove,
    sendResign,
    sendDrawAction,
    requestClockSync,
  }
}
