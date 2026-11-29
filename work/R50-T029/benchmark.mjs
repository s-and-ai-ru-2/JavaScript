import { performance } from 'node:perf_hooks'
import { minesweeper } from '../../Search/Minesweeper.js'

function makeBoard(size, seed) {
  let state = seed >>> 0
  return Array.from({ length: size }, () =>
    Array.from({ length: size }, () => {
      state = (1664525 * state + 1013904223) >>> 0
      return state / 2 ** 32 < 0.18
    })
  )
}

function reference(board) {
  return board.map((row, x) =>
    row.map((_, y) => {
      let count = 0
      for (let dx = -1; dx <= 1; dx++) {
        for (let dy = -1; dy <= 1; dy++) {
          const nx = x + dx
          const ny = y + dy
          if (
            (dx !== 0 || dy !== 0) &&
            nx >= 0 &&
            nx < board.length &&
            ny >= 0 &&
            ny < row.length &&
            board[nx][ny] === true
          ) {
            count++
          }
        }
      }
      return count
    })
  )
}

const results = []
for (const size of [64, 128, 256]) {
  const durations = []
  for (let repetition = 0; repetition < 5; repetition++) {
    const board = makeBoard(size, 5000 + size * 10 + repetition)
    const started = performance.now()
    const actual = minesweeper(board)
    durations.push(performance.now() - started)
    const expected = reference(board)
    if (JSON.stringify(actual) !== JSON.stringify(expected)) {
      throw new Error(
        `Correctness mismatch at ${size}x${size}, repetition ${repetition + 1}`
      )
    }
  }
  const sorted = [...durations].sort((a, b) => a - b)
  results.push({
    size: `${size}x${size}`,
    cells: size * size,
    repetitions: 5,
    medianMs: Number(sorted[2].toFixed(3)),
    rangeMs: [Number(sorted[0].toFixed(3)), Number(sorted[4].toFixed(3))],
    allCorrect: true
  })
}

console.log(
  JSON.stringify(
    {
      node: process.version,
      seedPolicy: 'LCG; one deterministic seed per size and repetition',
      results
    },
    null,
    2
  )
)
