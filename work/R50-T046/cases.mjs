import { isDeepStrictEqual } from 'node:util'
import { lucas } from '../../Maths/LucasSeries.js'

const cases = [
  { input: 'lucas(0)', expected: 2, run: () => lucas(0) },
  { input: 'lucas(5)', expected: 11, run: () => lucas(5) }
]

const results = cases.map(({ input, expected, run }) => {
  const actual = run()
  return { input, expected, actual, pass: isDeepStrictEqual(actual, expected) }
})
// Infinity is not valid JSON, so write it as a string
const show = (key, value) => (value === Infinity ? 'Infinity' : value)
console.log(JSON.stringify(results, show, 2))
if (results.some((r) => !r.pass)) process.exit(1)
