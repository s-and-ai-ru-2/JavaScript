/**
 * @function octalToDecimal
 * @description Converts a non-negative base-10 integer whose decimal digits encode an octal
 *   number into its base-10 decimal integer value.
 *   Preconditions & domain: expects a non-negative safe integer `num >= 0` composed of octal
 *   digits `0..7` (smallest valid input `num = 0` skips the `while (num > 0)` loop and returns `0`).
 *   Invariants:
 *   1. Base-8 round-trip identity: for every valid octal-digit integer `x >= 0`,
 *      `octalToDecimal(x).toString(8) === String(x)` and `octalToDecimal(x) === parseInt(String(x), 8)`.
 *   2. Horner / digit-append homomorphism: for any valid octal-digit integer `x >= 0` and octal
 *      digit `d` in `0..7`, `octalToDecimal(10 * x + d) === 8 * octalToDecimal(x) + d`.
 *   3. Pure determinism: repeated calls with equal primitive inputs return identical numbers with
 *      no external state mutation.
 * @param {number} num - Non-negative integer whose decimal digits represent an octal value.
 * @returns {number} Equivalent base-10 decimal integer.
 */
function octalToDecimal(num) {
  let dec = 0
  let base = 1
  while (num > 0) {
    const r = num % 10
    num = Math.floor(num / 10)
    dec = dec + r * base
    base = base * 8
  }
  return dec
}

export { octalToDecimal }

// > octalToDecimal(56)
// 46

// > octalToDecimal(2365)
// 1269
