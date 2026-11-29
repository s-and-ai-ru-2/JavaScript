import { modularBinaryExponentiation } from '../ModularBinaryExponentiationRecursive'

describe('modularBinaryExponentiation', () => {
  it('returns one for the zero-exponent base case', () => {
    // Source precondition: ModularBinaryExponentiationRecursive.js:10 handles n === 0.
    // Independently, a^0 is 1; this implementation preserves that base-case result.
    expect(modularBinaryExponentiation(2, 0, 17)).toBe(1)
  })

  it('should return the binary exponentiation', () => {
    // Source precondition: ModularBinaryExponentiationRecursive.js:12-15 handles positive even n.
    // Independent arithmetic: 2^10 = 1024 and 1024 mod 17 = 4.
    expect(modularBinaryExponentiation(2, 10, 17)).toBe(4)
  })
})
