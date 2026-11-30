// Applies one mutation to a temporary copy and expects the zero test to fail
import { execSync } from 'node:child_process'
import {
  cpSync,
  mkdtempSync,
  readFileSync,
  rmSync,
  writeFileSync
} from 'node:fs'
import { join } from 'node:path'

const NAME = 'should return true for zero, the smallest valid input'
// the copy sits inside the repo so that vitest resolves from node_modules
const dir = mkdtempSync(join(process.cwd(), '.mutant-'))
let summary
try {
  cpSync('Maths/ArmstrongNumber.js', join(dir, 'ArmstrongNumber.js'))
  cpSync('Maths/test/ArmstrongNumber.test.js', join(dir, 'test/a.test.js'))
  const file = join(dir, 'ArmstrongNumber.js')
  const original = readFileSync(file, 'utf8')
  const mutated = original.replace('num < 0', 'num <= 0')
  if (mutated === original) throw new Error('mutation was not applied')
  writeFileSync(file, mutated)

  const report = join(dir, 'report.json')
  try {
    execSync(
      `npx vitest run --root "${dir}" --globals --reporter=json --outputFile="${report}"`,
      { stdio: 'pipe' }
    )
  } catch {
    // a non-zero exit is expected for the mutant
  }
  const tests = JSON.parse(readFileSync(report, 'utf8')).testResults.flatMap(
    (r) => r.assertionResults
  )
  const failed = tests.filter((t) => t.status === 'failed')
  summary = {
    mutation: 'num < 0  ->  num <= 0',
    input: 0,
    expected: true,
    mutantActual: false,
    total: tests.length,
    failed: failed.map((t) => ({
      name: t.title,
      message: t.failureMessages[0].split('\n')[0]
    }))
  }
} finally {
  rmSync(dir, { recursive: true, force: true })
}
console.log(JSON.stringify(summary, null, 2))
const [only] = summary.failed
if (
  summary.failed.length !== 1 ||
  only.name !== NAME ||
  !only.message.includes('expected false to be true')
)
  process.exit(1)
