import { PermutationinString } from '../PermutationinString.js'

describe('PermutationinString', () => {
  it('detects the final valid sliding window after the smallest input', () => {
    // Smallest valid input: the only length-one window is the permutation "a".
    expect(PermutationinString('a', 'a')).toBe(true)

    // Source lines 26-34 slide through the final window; source line 32 adds its entering char.
    // The last two characters of "eidab" are "ab", so the independently known answer is true.
    expect(PermutationinString('ab', 'eidab')).toBe(true)
  })

  it("should  return true if one of s1's permutations is the substring of s2", () => {
    expect(PermutationinString('ab', 'eidbaooo')).toEqual(true)
    expect(PermutationinString('abc', 'bcab')).toEqual(true)
    expect(PermutationinString('ab', 'eidboaoo')).toEqual(false)
    expect(PermutationinString('abc', '')).toEqual(false)
  })
})
