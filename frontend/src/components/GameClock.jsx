import { useEffect, useState } from 'react'

const LOW_TIME_THRESHOLD_MS = 20000
const TICK_INTERVAL_MS = 100

function formatClockTime(milliseconds) {
  const safeMs = Math.max(0, milliseconds)
  const totalSeconds = Math.floor(safeMs / 1000)
  const hours = Math.floor(totalSeconds / 3600)
  const minutes = Math.floor((totalSeconds % 3600) / 60)
  const seconds = totalSeconds % 60

  if (hours > 0) {
    return `${hours}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
  }

  if (safeMs < LOW_TIME_THRESHOLD_MS) {
    const tenths = Math.floor((safeMs % 1000) / 100)
    return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}.${tenths}`
  }

  return `${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`
}

export default function GameClock({
  timeRemainingMs,
  syncedAtMs,
  isRunning,
  onExpire,
}) {
  const [displayMs, setDisplayMs] = useState(timeRemainingMs)

  useEffect(() => {
    setDisplayMs(timeRemainingMs)
    if (!isRunning) {
      return undefined
    }

    let expiredNotified = false
    const intervalId = window.setInterval(() => {
      const elapsedMs = Date.now() - syncedAtMs
      const remaining = Math.max(0, timeRemainingMs - elapsedMs)
      setDisplayMs(remaining)
      if (remaining === 0 && !expiredNotified) {
        expiredNotified = true
        onExpire?.()
      }
    }, TICK_INTERVAL_MS)

    return () => window.clearInterval(intervalId)
  }, [timeRemainingMs, syncedAtMs, isRunning, onExpire])

  const isLowTime = displayMs <= LOW_TIME_THRESHOLD_MS
  const clockClass = [
    'game-clock',
    isRunning ? 'game-clock-active' : '',
    isLowTime && isRunning ? 'game-clock-low' : '',
  ]
    .filter(Boolean)
    .join(' ')

  return <span className={clockClass}>{formatClockTime(displayMs)}</span>
}
