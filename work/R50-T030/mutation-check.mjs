import assert from 'node:assert/strict'
import { readFile, writeFile, rm } from 'node:fs/promises'
import { pathToFileURL } from 'node:url'

const sourcePath = new URL(
  '../../Dynamic-Programming/Sliding-Window/PermutationinString.js',
  import.meta.url
)
const source = await readFile(sourcePath, 'utf8')
const mutation = 's2Set[c2] += 2'
const mutantSource = source.replace('s2Set[c2]++', mutation)
assert.notEqual(
  mutantSource,
  source,
  'the intended increment mutation must apply exactly once'
)

const mutantPath = new URL('./mutated-PermutationinString.mjs', import.meta.url)
try {
  await writeFile(mutantPath, mutantSource)
  const original = await import(pathToFileURL(sourcePath.pathname).href)
  const mutant = await import(pathToFileURL(mutantPath.pathname).href)
  const input = ['ab', 'eidab']
  const expected = true
  const originalResult = original.PermutationinString(...input)
  const mutantResult = mutant.PermutationinString(...input)
  assert.equal(
    originalResult,
    expected,
    'original must satisfy the named regression fixture'
  )
  assert.notEqual(
    mutantResult,
    expected,
    'regression fixture must reject the count +2 mutant'
  )
  console.log(
    JSON.stringify(
      {
        input,
        expected,
        originalResult,
        mutant: mutation,
        mutantResult,
        detected: true
      },
      null,
      2
    )
  )
} finally {
  await rm(mutantPath, { force: true })
}
