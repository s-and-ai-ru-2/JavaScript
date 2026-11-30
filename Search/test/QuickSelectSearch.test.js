import { quickSelectSearch } from '../QuickSelectSearch'

/**
 * Boundary table for quickSelectSearch (Search/QuickSelectSearch.js)
 *
 * Source contract (lines 14-16):
 *   if (!array || array.length <= k)  →  throws Error('Invalid arguments')
 *
 * Supported domain:
 *   array  – a non-null, non-empty array with at least k+1 elements
 *   k      – integer, 0 <= k < array.length
 *
 * Boundaries:
 *   | boundary                        | side       | test below              |
 *   |---------------------------------|------------|-------------------------|
 *   | array is null/undefined         | unsupported| throws                  |
 *   | array.length <= k (k too large) | unsupported| throws                  |
 *   | k = 0 (smallest valid k)        | supported  | single-element slice    |
 *   | k = array.length-1 (largest k) | unsupported| throws (array.length<=k)|
 *   | ordinary interior k             | supported  | correct k-th element    |
 */

describe('quickSelectSearch – boundary cases', () => {
  // ── Unsupported boundaries (source line 14-16) ──────────────────────────

  it('throws for a null array (source line 14: !array)', () => {
    // precondition: null fails the !array guard
    expect(() => quickSelectSearch(null, 0)).toThrow('Invalid arguments')
  })

  it('throws when array.length === k (source line 14: array.length <= k)', () => {
    // array [5] has length 1; k=1 → 1 <= 1 → throws
    expect(() => quickSelectSearch([5], 1)).toThrow('Invalid arguments')
  })

  it('throws when array.length < k (source line 14: array.length <= k)', () => {
    // array [3,1] has length 2; k=5 → 2 <= 5 → throws
    expect(() => quickSelectSearch([3, 1], 5)).toThrow('Invalid arguments')
  })

  // ── Smallest valid input: single-element array, k = 0 ───────────────────

  it('k=0 on a one-element array returns that element in position 0', () => {
    // smallest valid input: array.length=1, k=0 → 1 > 0, passes guard
    // expected: the sole element stays at index 0
    const arr = [42]
    const result = quickSelectSearch(arr, 0)
    // The function returns the array itself (source: "return array")
    expect(result[0]).toBe(42)
    expect(result).toBe(arr) // in-place mutation
  })

  // ── Ordinary interior input ──────────────────────────────────────────────

  it('k=2 on [5,3,1,4,2]: element at index 2 equals the 3rd smallest (3)', () => {
    // independently calculated: sorted order is [1,2,3,4,5]; 3rd smallest = 3
    // precondition: array.length(5) > k(2) ✓ (source line 14)
    const arr = [5, 3, 1, 4, 2]
    quickSelectSearch(arr, 2)
    // The k-th element (index 2) must be in its final sorted position
    expect(arr[2]).toBe(3)
    // All elements before index k must be smaller than arr[k]
    expect(arr[0]).toBeLessThan(arr[2])
    expect(arr[1]).toBeLessThan(arr[2])
  })

  it('mutates the array in place and returns the same array reference', () => {
    // source: "Modifies the passed in array *in place*" and "return array"
    const arr = [9, 1, 7, 3]
    const result = quickSelectSearch(arr, 1)
    expect(result).toBe(arr)
  })
})
