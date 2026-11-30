import { octalToDecimal } from '../OctToDecimal'

/**
 * Deterministic Mulberry32 PRNG (fixed seed) that generates valid integers
 * composed strictly of octal digits {0..7} in decimal representation.
 */
function createSeededGenerator(seed) {
  let state = seed >>> 0
  return function nextUint32() {
    state = (state + 0x6d2b79f5) >>> 0
    let t = Math.imul(state ^ (state >>> 15), 1 | state)
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296
  }
}

function generateBoundedOctalLiterals(seed, count) {
  const rand = createSeededGenerator(seed)
  const cases = [0, 1, 7, 10, 56, 77, 100, 2365]
  while (cases.length < count) {
    const length = 1 + Math.floor(rand() * 10) // up to 10 octal digits (< Number.MAX_SAFE_INTEGER)
    let decimalEncodedOctal = 0
    for (let i = 0; i < length; i++) {
      const digit = Math.floor(rand() * 8) // strictly in {0..7}
      decimalEncodedOctal = decimalEncodedOctal * 10 + digit
    }
    cases.push(decimalEncodedOctal)
  }
  return cases
}

test('The Decimal representation of Octal number 56 is 46', () => {
  const res = octalToDecimal(56)
  expect(res).toBe(46)
})

test('The Decimal representation of Octal number 99 is 81', () => {
  const res = octalToDecimal(99)
  expect(res).toBe(81)
})

test('The Decimal representation of Octal number 17 is 15', () => {
  const res = octalToDecimal(17)
  expect(res).toBe(15)
})

test('The Decimal representation of Octal number 100 is 64', () => {
  const res = octalToDecimal(100)
  expect(res).toBe(64)
})

test('The Decimal representation of Octal number 0 is 0', () => {
  const res = octalToDecimal(0)
  expect(res).toBe(0)
})

describe('Invariant and property checks for octalToDecimal', () => {
  test('satisfies positional and Horner invariants on literal smallest and ordinary fixtures', () => {
    // Smallest valid input (Conversions/OctToDecimal.js:2,4,10 -> while (num > 0) skipped, returns 0)
    expect(octalToDecimal(0)).toBe(0)
    expect(octalToDecimal(0).toString(8)).toBe('0')

    // Ordinary input 56 -> 5*8 + 6 = 46 (Conversions/OctToDecimal.js:5-8)
    expect(octalToDecimal(56)).toBe(46)
    expect(octalToDecimal(56)).toBe(8 * octalToDecimal(5) + 6)

    // Ordinary input 2365 -> 2*512 + 3*64 + 6*8 + 5 = 1269
    expect(octalToDecimal(2365)).toBe(1269)
    expect(octalToDecimal(2365)).toBe(8 * octalToDecimal(236) + 5)
  })

  test('preserves round-trip base-8 identity and Horner decomposition across 120 seeded valid cases', () => {
    const SEED = 2601010160
    const samples = generateBoundedOctalLiterals(SEED, 120)
    expect(samples).toHaveLength(120)

    for (const octLiteral of samples) {
      const actual = octalToDecimal(octLiteral)
      const freshCopy = Number(String(octLiteral))
      expect(typeof actual).toBe('number')
      expect(actual).toBe(octalToDecimal(freshCopy))

      // Invariant 1: base-8 round-trip identity (octalToDecimal(x).toString(8) === String(x))
      expect(actual.toString(8)).toBe(String(octLiteral))
      expect(actual).toBe(parseInt(String(octLiteral), 8))

      // Invariant 2: Horner / digit-append homomorphic step
      const head = Math.floor(octLiteral / 10)
      const tailDigit = octLiteral % 10
      expect(actual).toBe(8 * octalToDecimal(head) + tailDigit)
    }
  })
})
