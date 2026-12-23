import { GAME_RESULT, SECONDS_PER_MINUTE } from '../../app/constants'

export function formatTermination(termination) {
  return (termination || '').replaceAll('_', ' ')
}

export function formatOutcomeLabel(result, termination) {
  const formattedTermination = formatTermination(termination)
  if (result === GAME_RESULT.WHITE_WIN) {
    return `White wins (${formattedTermination})`
  }
  if (result === GAME_RESULT.BLACK_WIN) {
    return `Black wins (${formattedTermination})`
  }
  return `Draw (${formattedTermination})`
}

export function formatTimeControl(category, initialSeconds, incrementSeconds) {
  const minutes = Math.floor(initialSeconds / SECONDS_PER_MINUTE)
  return `${category} (${minutes}+${incrementSeconds})`
}

export function formatDuration(durationSeconds) {
  if (durationSeconds === null || durationSeconds === undefined) {
    return '—'
  }
  const minutes = Math.floor(durationSeconds / SECONDS_PER_MINUTE)
  const seconds = durationSeconds % SECONDS_PER_MINUTE
  return `${minutes}m ${String(seconds).padStart(2, '0')}s`
}

export function formatSignedDelta(ratingDelta) {
  return ratingDelta > 0 ? `+${ratingDelta}` : String(ratingDelta)
}

export function formatRatingDelta(ratingDelta) {
  if (ratingDelta === null || ratingDelta === undefined) {
    return 'Unrated'
  }
  return formatSignedDelta(ratingDelta)
}

export function groupMovesIntoPairs(moves) {
  const movePairs = []
  for (let index = 0; index < moves.length; index += 2) {
    movePairs.push({
      moveNumber: Math.floor(index / 2) + 1,
      whiteMove: moves[index] || null,
      whitePly: index + 1,
      blackMove: moves[index + 1] || null,
      blackPly: index + 2,
    })
  }
  return movePairs
}
