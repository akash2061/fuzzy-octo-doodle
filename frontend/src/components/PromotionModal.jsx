import { defaultPieces } from 'react-chessboard'

const PROMOTION_OPTIONS = [
  { code: 'q', suffix: 'Q', label: 'Queen' },
  { code: 'r', suffix: 'R', label: 'Rook' },
  { code: 'b', suffix: 'B', label: 'Bishop' },
  { code: 'n', suffix: 'N', label: 'Knight' },
]

export default function PromotionModal({ color, onSelect, onCancel }) {
  const colorPrefix = color === 'WHITE' ? 'w' : 'b'

  return (
    <div className="modal-backdrop" role="dialog" aria-modal="true" aria-label="Choose promotion piece">
      <div className="modal-card">
        <h3 style={{ marginTop: 0 }}>Promote Pawn</h3>
        <div className="promotion-grid">
          {PROMOTION_OPTIONS.map((option) => {
            const PieceRenderer = defaultPieces[`${colorPrefix}${option.suffix}`]
            return (
              <button
                key={option.code}
                type="button"
                className="promotion-btn"
                onClick={() => onSelect(option.code)}
                aria-label={`Promote to ${option.label}`}
              >
                <span className="promotion-piece-icon">
                  {PieceRenderer && <PieceRenderer />}
                </span>
                <span>{option.label}</span>
              </button>
            )
          })}
        </div>
        <button type="button" className="btn btn-secondary" onClick={onCancel}>
          Cancel
        </button>
      </div>
    </div>
  )
}
