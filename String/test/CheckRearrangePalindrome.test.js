import { palindromeRearranging } from '../CheckRearrangePalindrome'

describe('palindromeRearranging', () => {
  const FIXTURES = [
    ['', 'Empty string'],
    ['a', true],
    ['aba', true],
    ['ab', false],
    ['abba', true]
  ]

  test('uses fixed fixture results without normalization (source lines 13-20)', () => {
    FIXTURES.forEach(([input, expected]) => {
      expect(palindromeRearranging(input)).toBe(expected)
    })
  })

  test('returns the same fixture results on repeated fresh runs', () => {
    const firstRun = FIXTURES.map(([input]) => palindromeRearranging(input))
    const secondRun = FIXTURES.map(([input]) => palindromeRearranging(input))
    const expected = FIXTURES.map(([, result]) => result)

    expect(firstRun).toEqual(expected)
    expect(secondRun).toEqual(expected)
  })

  test('another valid input cannot alter a later fixture result', () => {
    expect(palindromeRearranging('xxyy')).toBe(true)

    FIXTURES.forEach(([input, expected]) => {
      expect(palindromeRearranging(input)).toBe(expected)
    })
  })

  test('does not mutate the input string', () => {
    const input = 'aabb'
    const snapshot = input
    expect(palindromeRearranging(input)).toBe(true)
    expect(input).toBe(snapshot)
  })
})
