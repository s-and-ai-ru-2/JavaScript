import { exponentialFunction } from '../ExponentialFunction'

/**
 * Independent closed-form partial-sum oracle:
 * For n === 0 (Maths/ExponentialFunction.js:15-17), returns 1.
 * For n >= 1 (Maths/ExponentialFunction.js:18-21), computes sum_{i=0}^{n-1} x^i / i!
 * via recursive factorial / explicit rational terms without calling exponentialFunction.
 */
function independentTaylorOracle(x, n) {
  if (n === 0) return 1
  const factorials = [1]
  for (let k = 1; k < n; k++) {
    factorials.push(factorials[k - 1] * k)
  }
  return factorials.reduce((acc, fact, i) => acc + Math.pow(x, i) / fact, 0)
}

describe('Tests for exponential function', () => {
  it('should be a function', () => {
    expect(typeof exponentialFunction).toEqual('function')
  })

  it('should throw TypeError for invalid inputs (precondition Maths/ExponentialFunction.js:12-14)', () => {
    expect(() => exponentialFunction(2, -34)).toThrow(TypeError)
    expect(() => exponentialFunction(2, -1)).toThrow(TypeError)
    expect(() => exponentialFunction(NaN, 5)).toThrow(TypeError)
    expect(() => exponentialFunction(2, NaN)).toThrow(TypeError)
  })

  it('should match literal expected outputs for smallest valid input and ordinary inputs', () => {
    // Smallest non-negative valid input pair (n = 0 boundary at line 15-17)
    expect(exponentialFunction(0, 0)).toBe(1)
    // Ordinary inputs with exact rational Taylor sums:
    // (1, 4) -> 1 + 1 + 1/2 + 1/6 = 8/3
    expect(exponentialFunction(1, 4)).toBeCloseTo(8 / 3, 15)
    // (2, 4) -> 1 + 2 + 4/2 + 8/6 = 19/3
    expect(exponentialFunction(2, 4)).toBeCloseTo(19 / 3, 15)
    // (0.5, 3) -> 1 + 0.5 + 0.25/2 = 1.625
    expect(exponentialFunction(0.5, 3)).toBe(1.625)
    // Existing high-order case
    expect(exponentialFunction(5, 20)).toBe(148.4131078683383)
  })

  it('should match independent reference oracle across 22 small valid inputs', () => {
    const smallValidCases = [
      [0, 0],
      [0, 1],
      [0, 5],
      [1, 0],
      [-1, 0],
      [1, 1],
      [1, 2],
      [1, 3],
      [1, 4],
      [1, 5],
      [2, 1],
      [2, 2],
      [2, 3],
      [2, 4],
      [-1, 3],
      [-2, 4],
      [0.5, 3],
      [1, 20],
      [2, 20],
      [-1, 20],
      [3, 25],
      [0.5, 20]
    ]

    for (const [power, order] of smallValidCases) {
      const actual = exponentialFunction(power, order)
      const expected = independentTaylorOracle(power, order)
      expect(typeof actual).toBe('number')
      expect(actual).toBeCloseTo(expected, 15)
    }

    // Converged high-order approximations match Math.exp(power) within 1e-12
    expect(exponentialFunction(2, 20)).toBeCloseTo(Math.exp(2), 12)
    expect(exponentialFunction(1, 20)).toBeCloseTo(Math.exp(1), 15)
    expect(exponentialFunction(-1, 20)).toBeCloseTo(Math.exp(-1), 15)
  })
})
