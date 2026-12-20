import { useMemo, useState } from 'react'
import { Chessboard } from 'react-chessboard'
import { BOARD_THEMES, DEFAULT_BOARD_THEME } from '../features/chess/boardThemes'
import { findKingSquare, parseFenBoard, squareNameToCoords } from '../features/chess/fenUtils'

function colorFromPieceType(pieceType) {
  if (!pieceType) {
    return null
  }
  return pieceType.startsWith('w') ? 'WHITE' : 'BLACK'
}

export default function ChessBoard({
  fen,
  legalMoves = [],
  lastMoveUci = '',
  isCheck = false,
  turn = 'WHITE',
  flipped = false,
  interactive = true,
  allowedColor = null,
  boardTheme = DEFAULT_BOARD_THEME,
  onMoveAttempt,
}) {
  const [selectedSquare, setSelectedSquare] = useState(null)
  const boardMatrix = useMemo(() => parseFenBoard(fen), [fen])
  const activeTheme = BOARD_THEMES[boardTheme] || BOARD_THEMES[DEFAULT_BOARD_THEME]

  const destinationsBySource = useMemo(() => {
    const map = new Map()
    for (const uci of legalMoves) {
      const from = uci.slice(0, 2)
      const to = uci.slice(2, 4)
      if (!map.has(from)) {
        map.set(from, new Set())
      }
      map.get(from).add(to)
    }
    return map
  }, [legalMoves])

  const canMoveColor = (color) => {
    if (!interactive || !color || color !== turn) {
      return false
    }
    return !allowedColor || color === allowedColor
  }

  const squareStyles = useMemo(() => {
    const styles = {}

    if (lastMoveUci && lastMoveUci.length >= 4) {
      styles[lastMoveUci.slice(0, 2)] = { backgroundColor: activeTheme.lastMoveSquare }
      styles[lastMoveUci.slice(2, 4)] = { backgroundColor: activeTheme.lastMoveSquare }
    }

    if (selectedSquare) {
      styles[selectedSquare] = { backgroundColor: activeTheme.selectedSquare }
      const legalTargets = destinationsBySource.get(selectedSquare)
      if (legalTargets) {
        for (const targetSquare of legalTargets) {
          const { row, col } = squareNameToCoords(targetSquare)
          const hasTargetPiece = Boolean(boardMatrix[row]?.[col])
          styles[targetSquare] = {
            ...(styles[targetSquare] || {}),
            background: hasTargetPiece
              ? 'radial-gradient(circle, rgba(0,0,0,0) 60%, rgba(0,0,0,0.32) 64%)'
              : 'radial-gradient(circle, rgba(0,0,0,0.28) 22%, rgba(0,0,0,0) 25%)',
          }
        }
      }
    }

    if (isCheck) {
      const checkedKingSquare = findKingSquare(boardMatrix, turn)
      if (checkedKingSquare) {
        styles[checkedKingSquare] = {
          background: 'radial-gradient(circle, #e05a47 22%, rgba(224,90,71,0.45) 75%)',
        }
      }
    }

    return styles
  }, [
    lastMoveUci,
    selectedSquare,
    destinationsBySource,
    boardMatrix,
    isCheck,
    turn,
    activeTheme,
  ])

  const attemptMove = (sourceSquare, targetSquare) => {
    const validTargets = destinationsBySource.get(sourceSquare)
    if (!validTargets || !validTargets.has(targetSquare)) {
      return false
    }
    setSelectedSquare(null)
    onMoveAttempt(sourceSquare, targetSquare)
    return true
  }

  const handlePieceDrop = ({ sourceSquare, targetSquare }) => {
    if (!interactive || !targetSquare || sourceSquare === targetSquare) {
      return false
    }
    return attemptMove(sourceSquare, targetSquare)
  }

  const handleSquareClick = ({ piece, square }) => {
    if (!interactive) {
      return
    }
    if (selectedSquare && selectedSquare !== square) {
      if (attemptMove(selectedSquare, square)) {
        return
      }
    }
    const clickedColor = colorFromPieceType(piece?.pieceType)
    if (canMoveColor(clickedColor)) {
      setSelectedSquare((previous) => (previous === square ? null : square))
      return
    }
    setSelectedSquare(null)
  }

  const handleCanDragPiece = ({ piece }) => {
    return canMoveColor(colorFromPieceType(piece?.pieceType))
  }

  return (
    <div className="chessboard-frame">
      <Chessboard
        options={{
          position: fen,
          boardOrientation: flipped ? 'black' : 'white',
          allowDragging: interactive,
          showNotation: true,
          animationDurationInMs: 180,
          boardStyle: {
            borderRadius: '6px',
            boxShadow: '0 8px 24px rgba(0, 0, 0, 0.35)',
          },
          lightSquareStyle: { backgroundColor: activeTheme.lightSquare },
          darkSquareStyle: { backgroundColor: activeTheme.darkSquare },
          squareStyles,
          canDragPiece: handleCanDragPiece,
          onPieceDrop: handlePieceDrop,
          onSquareClick: handleSquareClick,
        }}
      />
    </div>
  )
}
