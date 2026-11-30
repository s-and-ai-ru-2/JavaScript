import { checkSnakeCase } from '../CheckSnakeCase'

/**
 * Independent reference oracle for checkSnakeCase
 * (String/CheckSnakeCase.js, line 15: regex matches any string with an underscore)
 *
 * The regex matches any string that contains an underscore (the [a-zA-Z]*
 * part allows zero letters after _). Oracle is an explicit truth table
 * computed WITHOUT calling checkSnakeCase — verified by manual regex analysis.
 *
 * Precondition (line 11-13): input must be a string or TypeError is thrown.
 */

// Explicit result table: [input, expected, reason]
// Expected values independently calculated before running the implementation.
const TRUTH_TABLE = [
  // Smallest valid inputs
  ['_', true, 'single underscore — smallest snake_case boundary (line 15)'],
  ['a', false, 'single letter — no underscore'],
  ['', false, 'empty string — no underscore'],

  // Ordinary snake_case inputs (expected true)
  ['hello_world', true, 'classic two-word snake_case'],
  ['docker_build', true, 'existing test case preserved'],
  ['foo_bar', true, 'two short words'],
  ['a_b', true, 'minimal two-identifier snake_case'],
  ['_leading', true, 'leading underscore'],
  ['trailing_', true, 'trailing underscore'],
  ['two_under_scores', true, 'multiple underscores'],
  ['UPPER_CASE', true, 'upper-snake_case'],
  ['Mixed_Case', true, 'mixed case with underscore'],
  ['x_1', true, 'letter then digit after underscore'],
  ['__double', true, 'double leading underscore'],
  ['a_b_c_d', true, 'four segments'],
  ['snake_case_function', true, 'long snake_case identifier'],
  ['a_', true, 'letter + underscore, no suffix letter'],
  ['_a', true, 'underscore then letter'],

  // Non-snake_case inputs (expected false)
  ['dockerBuild', false, 'camelCase — existing test case preserved'],
  ['CamelCase', false, 'PascalCase'],
  ['kebab-case', false, 'kebab-case uses hyphen not underscore'],
  ['helloworld', false, 'all lowercase no separator'],
  ['ALLCAPS', false, 'all uppercase no underscore'],
  ['hello world', false, 'space-separated'],
  ['hello.world', false, 'dot-separated'],
  ['hello123', false, 'alphanumeric no underscore'],
  ['FooBarBaz', false, 'PascalCase three words'],
  ['camelCaseValue', false, 'camelCase three words']
]

describe('checkSnakeCase', () => {
  // ── Original tests preserved ───────────────────────────────────────────

  it('throws TypeError for non-string number input (source line 11-13)', () => {
    expect(() => checkSnakeCase(0)).toThrow(TypeError)
    expect(() => checkSnakeCase(0)).toThrow('Argument is not a string.')
  })

  it('throws TypeError for null input (source line 11-13)', () => {
    expect(() => checkSnakeCase(null)).toThrow(TypeError)
  })

  it('throws TypeError for undefined input (source line 11-13)', () => {
    expect(() => checkSnakeCase(undefined)).toThrow(TypeError)
  })

  it('throws TypeError for array input (source line 11-13)', () => {
    expect(() => checkSnakeCase(['snake_case'])).toThrow(TypeError)
  })

  // ── Smallest valid input spot-checks (source line 10, 15) ─────────────

  it('smallest valid input "_" returns true (source line 15: regex matches lone underscore)', () => {
    // precondition: typeof "_" === "string" (line 11) ✓
    // expected: true — independently: the regex in line 15 matches any string with an underscore
    expect(checkSnakeCase('_')).toBe(true)
  })

  it('ordinary input "hello_world" returns true (source line 15)', () => {
    // precondition: typeof "hello_world" === "string" (line 11) ✓
    // expected: true — independently: contains underscore
    expect(checkSnakeCase('hello_world')).toBe(true)
  })

  it('empty string "" returns false (source line 15: no underscore)', () => {
    // precondition: typeof "" === "string" (line 11) ✓
    // expected: false — independently: empty string has no underscore
    expect(checkSnakeCase('')).toBe(false)
  })

  it('does not mutate the input string', () => {
    const original = 'hello_world'
    checkSnakeCase(original)
    expect(original).toBe('hello_world')
  })

  // ── Reference-comparison over all 28 truth-table entries ──────────────
  // Oracle is the explicit TRUTH_TABLE above — does NOT call checkSnakeCase.

  TRUTH_TABLE.forEach(([input, expected, reason]) => {
    it(
      'ref: checkSnakeCase(' +
        JSON.stringify(input) +
        ') === ' +
        expected +
        ' — ' +
        reason,
      () => {
        expect(checkSnakeCase(input)).toBe(expected)
      }
    )
  })
})
