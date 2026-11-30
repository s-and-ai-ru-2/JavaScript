import { meterToFeet, feetToMeter } from '../MeterToFeetConversion'

describe('Testing conversion of Meter to Feet', () => {
  it('with feet value', () => {
    expect(meterToFeet(30.48)).toBe(100)
  })
})

describe('Testing conversion of Feet to Meter', () => {
  it('smallest valid input 0 feet returns 0 meters (source lines 13-14: finite non-negative feet is multiplied by 0.3048)', () => {
    expect(feetToMeter(0)).toBe(0)
  })

  it('ordinary input 10 feet returns 3.048 meters (source lines 13-14)', () => {
    expect(feetToMeter(10)).toBe(3.048)
  })

  it('preserves the conversion invariant with 100 seeded bounded inputs', () => {
    let state = 0x5eed1234
    let smallestFailure = null

    for (let index = 0; index < 100; index++) {
      state = (Math.imul(state, 1664525) + 1013904223) >>> 0
      const feet = (state % 10001) / 10
      const meters = feetToMeter(feet)

      if (feet === 0) {
        expect(meters).toBe(0)
        continue
      }

      const observedRatio = meters / feet
      if (Math.abs(observedRatio - 0.3048) > 1e-12) {
        smallestFailure = smallestFailure ?? { feet, meters, observedRatio }
      }

      expect(observedRatio).toBeCloseTo(0.3048, 12)
    }

    expect(smallestFailure).toBeNull()
  })
})
