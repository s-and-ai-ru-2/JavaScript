// CheckSnakeCase method checks the given string is in snake_case or not.

// Problem Source & Explanation: https://en.wikipedia.org/wiki/Naming_convention_(programming)

/**
 * checkSnakeCase returns true if varName matches the snake_case pattern,
 * false otherwise.
 *
 * Contract:
 * - Input: varName must be a string; any other type throws TypeError('Argument is not a string.') (line 11-13).
 * - Returns: true when the string contains at least one underscore character
 *   (the pattern on line 15 matches any string with an underscore
 *   because the letter group allows zero letters after the underscore).
 *   Example: "hello_world" returns true; "helloWorld" returns false; "_" returns true.
 * - Mutation: none — strings are immutable in JavaScript.
 * - Dependencies: none.
 *
 * @param {string} varName - The identifier string to test.
 * @returns {boolean} true if the string contains an underscore, false otherwise.
 * @throws {TypeError} If varName is not a string.
 */
const checkSnakeCase = (varName) => {
  // firstly, check that input is a string or not.
  if (typeof varName !== 'string') {
    throw new TypeError('Argument is not a string.')
  }

  const pat = /(.*?)_([a-zA-Z])*/
  return pat.test(varName)
}

export { checkSnakeCase }
