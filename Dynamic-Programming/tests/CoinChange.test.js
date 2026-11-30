import { change, coinChangeMin } from '../CoinChange'

test('Base Case 1', () => {
  const coins = [2, 3, 5]
  const amount = 0
  expect(change(coins, amount)).toBe(1)
  expect(coinChangeMin(coins, amount)).toBe(0)
})
test('Base Case 2', () => {
  const coins = []
  const amount = 100
  expect(change(coins, amount)).toBe(0)
  expect(coinChangeMin(coins, amount)).toBe(-1)
})
test('Test Case 1', () => {
  const coins = [2, 4, 5]
  const amount = 12
  expect(change(coins, amount)).toBe(5)
  expect(coinChangeMin(coins, amount)).toBe(3)
})
test('Test Case 2', () => {
  const coins = [5, 2, 3, 7, 6, 1, 12, 11, 9, 15]
  const amount = 45
  expect(change(coins, amount)).toBe(12372)
  expect(coinChangeMin(coins, amount)).toBe(3)
})
test('Test Case 3', () => {
  const coins = [2]
  const amount = 3
  expect(change(coins, amount)).toBe(0)
  expect(coinChangeMin(coins, amount)).toBe(-1)
})
test('Test Case 4', () => {
  const coins = [3, 5, 7, 8, 9, 10, 11]
  const amount = 500
  expect(change(coins, amount)).toBe(35502874)
  expect(coinChangeMin(coins, amount)).toBe(46)
})
test('Test Case 5', () => {
  const coins = [10]
  const amount = 10
  expect(change(coins, amount)).toBe(1)
  expect(coinChangeMin(coins, amount)).toBe(1)
})

test('Contract R50-T031: smallest valid input (coins = [1], amount = 0 -> 1) without mutation', () => {
  const coins = [1]
  const amount = 0
  expect(change(coins, amount)).toBe(1)
  expect(coins).toEqual([1])
})

test('Contract R50-T031: ordinary input (coins = [1, 2, 5], amount = 5 -> 4) without mutation', () => {
  const coins = [1, 2, 5]
  const amount = 5
  expect(change(coins, amount)).toBe(4)
  expect(coins).toEqual([1, 2, 5])
})

test('Contract R50-T031: domain boundary repeated coin value (coins = [1, 1, 2], amount = 3 -> 6) without mutation', () => {
  const coins = [1, 1, 2]
  const amount = 3
  expect(change(coins, amount)).toBe(6)
  expect(coins).toEqual([1, 1, 2])
})
