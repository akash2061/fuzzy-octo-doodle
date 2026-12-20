function groupMovesIntoPairs(moves) {
  const pairs = []
  for (let index = 0; index < moves.length; index += 2) {
    pairs.push({
      moveNumber: Math.floor(index / 2) + 1,
      whiteMove: moves[index] || null,
      blackMove: moves[index + 1] || null,
    })
  }
  return pairs
}

export default function MoveListPanel({ moves = [] }) {
  const movePairs = groupMovesIntoPairs(moves)

  return (
    <div className="move-list-panel">
      <h4 style={{ margin: '0 0 0.5rem 0' }}>Moves</h4>
      {movePairs.length === 0 ? (
        <p className="muted" style={{ margin: 0, fontSize: '0.88rem' }}>
          No moves yet.
        </p>
      ) : (
        <div className="move-list-scroll">
          <table className="table move-table">
            <thead>
              <tr>
                <th>#</th>
                <th>White</th>
                <th>Black</th>
              </tr>
            </thead>
            <tbody>
              {movePairs.map((pair) => (
                <tr key={pair.moveNumber}>
                  <td className="muted">{pair.moveNumber}.</td>
                  <td>{pair.whiteMove?.notation || ''}</td>
                  <td>{pair.blackMove?.notation || ''}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
