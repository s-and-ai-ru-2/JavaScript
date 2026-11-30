/**
 * Isolates the unsigned fractional (decimal) portion of a fixed-point number.
 *
 * Supported domain & boundary contract (established by lines 20-22):
 * - Valid interior: Finite numbers (or fixed-point numeric strings) with a decimal point
 *   in standard non-exponential notation (e.g. `12.34` -> `0.34`, `-12.34` -> `0.34`, `0.5` -> `0.5`).
 * - Valid boundary: `0` (smallest non-negative boundary input -> `0`).
 * - Sentinel boundary (line 22): Inputs whose coerced string produces `NaN` after stripping
 *   leading `[-\d]+.` (e.g. negative integers `-5` -> `"."`, non-numeric strings `'abc'`, `NaN`, `undefined`)
 *   return the fallback sentinel `0`.
 * - Explicitly unsupported / undefined outside fixed-point decimal notation:
 *   Positive integers without a decimal point (e.g. `5` -> `5`), exponential notation (`1e-7`),
 *   and non-finite values (`Infinity`, `-Infinity`).
 *
 * Does not mutate any external state or input values.
 *
 * @param {number} number - A finite decimal number in standard fixed-point notation.
 * @returns {number} The unsigned fractional component in `[0, 1)`, or `0` when `parseFloat` yields `NaN`.
 */
export const decimalIsolate = (number) => {
  const answer = parseFloat((number + '').replace(/^[-\d]+./, '.'))
  return isNaN(answer) === true ? 0 : answer
}
