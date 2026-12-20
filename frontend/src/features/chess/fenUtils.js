export const STARTING_FEN = 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR w KQkq - 0 1'
const FILES = ['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h']

export function squareNameToCoords(squareName) {
  const fileIndex = FILES.indexOf(squareName[0])
  const rankIndex = 8 - Number(squareName[1])
  return { row: rankIndex, col: fileIndex }
}

function coordsToSquareName(row, col) {
  return `${FILES[col]}${8 - row}`
}

export function parseFenBoard(fen) {
  const placement = (fen || STARTING_FEN).split(' ')[0]
  const rows = placement.split('/')
  const board = []

  for (let rowIndex = 0; rowIndex < 8; rowIndex += 1) {
    const rowString = rows[rowIndex] || ''
    const boardRow = []
    for (const char of rowString) {
      const digit = Number(char)
      if (!Number.isNaN(digit)) {
        for (let emptyIndex = 0; emptyIndex < digit; emptyIndex += 1) {
          boardRow.push(null)
        }
      } else {
        boardRow.push(char)
      }
    }
    board.push(boardRow)
  }

  return board
}

export function findKingSquare(board, color) {
  const targetPiece = color === 'WHITE' ? 'K' : 'k'
  for (let row = 0; row < 8; row += 1) {
    for (let col = 0; col < 8; col += 1) {
      if (board[row][col] === targetPiece) {
        return coordsToSquareName(row, col)
      }
    }
  }
  return null
}

export function isPromotionMove(board, fromSquare, toSquare) {
  const { row: fromRow, col: fromCol } = squareNameToCoords(fromSquare)
  const { row: toRow } = squareNameToCoords(toSquare)
  const piece = board[fromRow]?.[fromCol]
  if (piece === 'P' && toRow === 0) {
    return true
  }
  return piece === 'p' && toRow === 7
}
