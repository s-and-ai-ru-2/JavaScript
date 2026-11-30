import { isDeepStrictEqual } from 'node:util'
import { FloydWarshall } from '../../Graphs/FloydWarshall.js'

const cases = [
  {
    input: '[[0]]',
    expected: [[0]],
    run: () => FloydWarshall([[0]])
  },
  {
    input: 'two vertices, no edge',
    expected: [
      [0, Infinity],
      [Infinity, 0]
    ],
    run: () =>
      FloydWarshall([
        [0, Infinity],
        [Infinity, 0]
      ])
  }
]

const results = cases.map(({ input, expected, run }) => {
  const actual = run()
  return { input, expected, actual, pass: isDeepStrictEqual(actual, expected) }
})
// Infinity is not valid JSON, so write it as a string
const show = (key, value) => (value === Infinity ? 'Infinity' : value)
console.log(JSON.stringify(results, show, 2))
if (results.some((r) => !r.pass)) process.exit(1)
