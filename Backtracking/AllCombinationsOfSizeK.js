/**
 * Generates all combinations of size `k` from the integers `1..n` in lexicographical order.
 *
 * Decisive state transition in `findCombinations()`:
 * For each candidate `currentValue` (starting at `1`), recursion branches into two paths:
 * 1. Include `currentValue`: `currentCombination.push(currentValue++)` and recurse.
 * 2. Exclude `currentValue`: `currentCombination.pop()` and recurse with the incremented
 *    `currentValue`, then `currentValue--` restores the candidate before returning to the caller.
 * A combination is recorded when `currentCombination.length === k`, and branches with
 * `currentValue > n` terminate without recording.
 *
 * Worked example for `generateCombinations(3, 2)`:
 * - Start: `currentCombination = []`, `currentValue = 1`
 * - Include `1` -> `[1]` (`currentValue = 2`)
 *   - Include `2` -> `[1, 2]` (length === 2 -> record `[1, 2]`, return)
 *   - Exclude `2` -> `[1]` (`currentValue = 3`)
 *     - Include `3` -> `[1, 3]` (length === 2 -> record `[1, 3]`, return)
 *     - Exclude `3` -> `[1]` (`currentValue = 4 > 3` -> prune), restore `currentValue = 3`
 *   - Restore `currentValue = 2`
 * - Exclude `1` -> `[]` (`currentValue = 2`)
 *   - Include `2` -> `[2]` (`currentValue = 3`)
 *     - Include `3` -> `[2, 3]` (length === 2 -> record `[2, 3]`, return)
 *     - Exclude `3` -> `[2]` (`currentValue = 4 > 3` -> prune), restore `currentValue = 3`
 *   - Exclude `2` -> `[]` (`currentValue = 3`) -> `3 > 3` false, include `3` -> `[3]` -> prune, restore
 * - Result: `[[1, 2], [1, 3], [2, 3]]`
 *
 * @example
 * import { generateCombinations } from './AllCombinationsOfSizeK.js'
 *
 * const result = generateCombinations(3, 2)
 * console.log(JSON.stringify(result))
 * // Output: [[1,2],[1,3],[2,3]]
 *
 * @param {number} n Upper bound of the integer range `1..n`.
 * @param {number} k Target size of each combination.
 * @returns {number[][]} All `k`-sized combinations from `1..n`.
 */
function generateCombinations(n, k) {
  let currentCombination = []
  let allCombinations = [] // will be used for storing all combinations
  let currentValue = 1

  function findCombinations() {
    if (currentCombination.length === k) {
      // Add the array of size k to the allCombinations array
      allCombinations.push([...currentCombination])
      return
    }
    if (currentValue > n) {
      // Check for exceeding the range
      return
    }
    currentCombination.push(currentValue++)
    findCombinations()
    currentCombination.pop()
    findCombinations()
    currentValue--
  }

  findCombinations()

  return allCombinations
}

export { generateCombinations }
