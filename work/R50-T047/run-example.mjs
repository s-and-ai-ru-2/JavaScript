// Runs the @example written above isMatrixValid and checks its shown output
import { readFileSync } from 'node:fs'
import { rowEchelon } from '../../Maths/RowEchelon.js'

const source = readFileSync(
  new URL('../../Maths/RowEchelon.js', import.meta.url),
  'utf8'
)
const doc = source.split('const isMatrixValid')[0].split('/**').pop()
const lines = [...doc.matchAll(/\* (rowEchelon\(.*\)) \/\/ => (.*)/g)]

const results = lines.map(([, call, expected]) => {
  let actual
  try {
    actual = JSON.stringify(
      new Function('rowEchelon', `return ${call}`)(rowEchelon)
    )
  } catch (error) {
    actual = `Error: ${error.message}`
  }
  return { input: call, expected, actual, pass: actual === expected }
})
console.log(JSON.stringify(results, null, 2))
if (results.length !== 4 || results.some((r) => !r.pass)) process.exit(1)
