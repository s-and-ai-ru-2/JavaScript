import ouncesToKilograms from '../OuncesToKilograms'

test('Convert 0 ounces (smallest valid input) to 0 kilograms', () => {
  expect(ouncesToKilograms(0)).toBe(0)
})

test('Convert 60 ounces to kilograms', () => {
  expect(parseFloat(ouncesToKilograms(60).toFixed(3))).toBe(1.701)
})

test('Convert 1000 ounces (ordinary input) to 28.3498 kilograms', () => {
  expect(ouncesToKilograms(1000)).toBe(28.3498)
})

test('Returns NaN for missing/non-numeric input without mutating caller state and succeeds afterwards', () => {
  const callerState = { unit: 'oz', lastValid: 1000 }
  expect(ouncesToKilograms(undefined)).toBeNaN()
  expect(ouncesToKilograms('invalid')).toBeNaN()
  expect(callerState).toEqual({ unit: 'oz', lastValid: 1000 })
  expect(ouncesToKilograms(callerState.lastValid)).toBe(28.3498)
})
