import { Chess } from 'chess.js'

const COLOR_WHITE = 'WHITE'
const COLOR_BLACK = 'BLACK'

function toUci(move) {
  return `${move.from}${move.to}${move.promotion || ''}`
}

function buildChessInstance(fen, uciHistory = []) {
  if (uciHistory.length > 0) {
    const chessInstance = new Chess()
    for (const historicalUci of uciHistory) {
      chessInstance.move({
        from: historicalUci.slice(0, 2),
        to: historicalUci.slice(2, 4),
        promotion: historicalUci[4] || undefined,
      })
    }
    return chessInstance
  }
  return new Chess(fen)
}

function evaluateGameOutcome(chessInstance, movedByColor) {
  if (chessInstance.isCheckmate()) {
    return {
      result: movedByColor === COLOR_WHITE ? 'WHITE_WIN' : 'BLACK_WIN',
      termination: 'CHECKMATE',
    }
  }
  if (chessInstance.isStalemate()) {
    return { result: 'DRAW', termination: 'STALEMATE' }
  }
  if (chessInstance.isInsufficientMaterial()) {
    return { result: 'DRAW', termination: 'INSUFFICIENT_MATERIAL' }
  }
  if (chessInstance.isThreefoldRepetition()) {
    return { result: 'DRAW', termination: 'REPETITION' }
  }
  if (chessInstance.isDrawByFiftyMoves()) {
    return { result: 'DRAW', termination: 'FIFTY_MOVE' }
  }
  return { result: 'ONGOING', termination: 'NONE' }
}

export function getLocalLegalMoves(fen) {
  const chessInstance = new Chess(fen)
  return chessInstance.moves({ verbose: true }).map((move) => ({
    from: move.from,
    to: move.to,
    promotion: move.promotion || null,
    uci: toUci(move),
  }))
}

export function applyLocalMove(fen, uciMove, uciHistory = []) {
  const chessInstance = buildChessInstance(fen, uciHistory)
  const movedByColor = chessInstance.turn() === 'w' ? COLOR_WHITE : COLOR_BLACK

  let appliedMove
  try {
    appliedMove = chessInstance.move({
      from: uciMove.slice(0, 2),
      to: uciMove.slice(2, 4),
      promotion: uciMove[4] || undefined,
    })
  } catch {
    return null
  }

  if (!appliedMove) {
    return null
  }

  const { result, termination } = evaluateGameOutcome(chessInstance, movedByColor)
  const nextTurn = chessInstance.turn() === 'w' ? COLOR_WHITE : COLOR_BLACK

  return {
    fenAfter: chessInstance.fen(),
    uci: toUci(appliedMove),
    san: appliedMove.san,
    nextTurn,
    isCheck: chessInstance.inCheck(),
    result,
    termination,
    legalMoves:
      result === 'ONGOING'
        ? chessInstance.moves({ verbose: true }).map(toUci)
        : [],
  }
}
