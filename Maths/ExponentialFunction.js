/**
 * @function exponentialFunction
 * @description Calculates the n-term Taylor series partial sum approximation of e^power:
 *   sum_{i=0}^{n-1} (power^i / i!).
 *   Preconditions (lines 12-14): requires numeric `power` and numeric `n >= 0`, otherwise throws TypeError.
 *   Zero-order boundary (lines 15-17): returns `1` when `n === 0`.
 *   Representative result: `exponentialFunction(2, 4)` evaluates
 *   `2^0/0! + 2^1/1! + 2^2/2! + 2^3/3! = 1 + 2 + 2 + 4/3 = 19/3` (`6.333333333333333`),
 *   converging toward `e^2 ≈ 7.38905609893065` at higher `n` (e.g., `exponentialFunction(2, 20) = 7.3890560989301735`).
 * @param {number} power - Exponent x in e^x.
 * @param {number} n - Number of Taylor series terms (non-negative integer).
 * @returns {number} Taylor series partial sum approximation of e^power.
 * @url https://en.wikipedia.org/wiki/Exponential_function
 */
function exponentialFunction(power, n) {
  let output = 0
  let fac = 1
  if (isNaN(power) || isNaN(n) || n < 0) {
    throw new TypeError('Invalid Input')
  }
  if (n === 0) {
    return 1
  }
  for (let i = 0; i < n; i++) {
    output += power ** i / fac
    fac *= i + 1
  }
  return output
}

export { exponentialFunction }
