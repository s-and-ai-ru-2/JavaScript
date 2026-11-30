import { lucas } from '../LucasSeries'

describe('Nth Lucas Number', () => {
  it('should return the 20th Lucas Number', () => {
    expect(lucas(20)).toBe(15127)
  })

  it('should return the 20th Lucas Number', () => {
    expect(lucas(0)).toBe(2)
  })

  it('should return the 20th Lucas Number', () => {
    expect(lucas(100)).toBe(792070839848372100000)
  })

  // Precondition: index >= 0 (Maths/LucasSeries.js line 18) and an integer
  // (line 21). Expected values come from L0 = 2, L1 = 1, Ln = Ln-1 + Ln-2.
  it('should return 2 for the smallest valid index, 0', () => {
    expect(lucas(0)).toBe(2)
  })

  // 2, 1, 3, 4, 7, 11
  it('should return 11 for index 5', () => {
    expect(lucas(5)).toBe(11)
  })

  it('should reject a negative index', () => {
    expect(() => lucas(-1)).toThrow('Index cannot be Negative')
  })

  it('should reject a decimal index', () => {
    expect(() => lucas(1.5)).toThrow('Index cannot be a Decimal')
  })
})
