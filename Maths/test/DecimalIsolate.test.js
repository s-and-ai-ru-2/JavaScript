import { decimalIsolate } from '../DecimalIsolate'

describe('Testing decimalIsolate function', () => {
  // Smallest valid input on the non-negative decimal boundary (Maths/DecimalIsolate.js:8-9)
  it('returns 0 for the smallest non-negative boundary input 0', () => {
    expect(decimalIsolate(0)).toBe(0)
  })

  // Ordinary valid interior inputs (Maths/DecimalIsolate.js:7-8)
  it('isolates the fractional part of ordinary positive and negative decimal numbers', () => {
    expect(decimalIsolate(12.34)).toBe(0.34)
    expect(decimalIsolate(-12.34)).toBe(0.34)
    expect(decimalIsolate(0.5)).toBe(0.5)
    expect(decimalIsolate(-0.5)).toBe(0.5)
  })

  // Boundary between fixed-point decimal strings and integer / non-numeric sentinel inputs (Maths/DecimalIsolate.js:8-9)
  it('returns sentinel 0 when regex replacement yields non-numeric "." or NaN input', () => {
    expect(decimalIsolate(-5)).toBe(0)
    expect(decimalIsolate('abc')).toBe(0)
    expect(decimalIsolate(NaN)).toBe(0)
    expect(decimalIsolate(undefined)).toBe(0)
  })

  // Coercible numeric string on the valid string boundary (Maths/DecimalIsolate.js:8)
  it('coerces fixed-point decimal strings consistently with numbers', () => {
    expect(decimalIsolate('12.34')).toBe(0.34)
  })
})
