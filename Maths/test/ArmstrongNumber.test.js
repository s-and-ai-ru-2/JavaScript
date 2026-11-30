import { armstrongNumber } from '../ArmstrongNumber'

describe('ArmstrongNumber', () => {
  it('should return true for an armstrong number', () => {
    expect(armstrongNumber(371)).toBeTruthy()
  })

  it('should return false for a non-armstrong number', () => {
    expect(armstrongNumber(300)).toBeFalsy()
  })
  // Protects the boundary on Maths/ArmstrongNumber.js line 12: only values
  // below 0 are rejected, so 0 (0^1 = 0) is valid. A `num <= 0` bug fails here.
  it('should return true for zero, the smallest valid input', () => {
    expect(armstrongNumber(0)).toBe(true)
  })

  // 1^3 + 5^3 + 3^3 = 1 + 125 + 27 = 153
  it('should return true for the ordinary input 153', () => {
    expect(armstrongNumber(153)).toBe(true)
  })

  it('should return false for negative values', () => {
    expect(armstrongNumber(-2)).toBeFalsy()
  })
})
