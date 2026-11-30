/**
 * This function converts ounces to kilograms.
 * https://en.wikipedia.org/wiki/Ounce
 *
 * Total contract: does not throw or mutate external state. Missing (`undefined`)
 * or non-numeric inputs propagate through `(oz * 28.3498) / 1000` and return `NaN`.
 *
 * @param {number} oz - Amount of ounces to convert to kilograms
 * @returns {number} Equivalent mass in kilograms, or `NaN` for non-numeric input
 */
const ouncesToKilograms = (oz) => {
  return (oz * 28.3498) / 1000
}

export default ouncesToKilograms
