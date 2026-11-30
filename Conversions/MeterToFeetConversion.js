// Foot: https://en.wikipedia.org/wiki/Foot_(unit)

/**
 * Converts feet to meters.
 *
 * For finite non-negative feet values, this conversion preserves the
 * invariant feetToMeter(feet) / feet === 0.3048 for every positive value.
 * Strings and non-finite or negative values are outside the documented domain.
 *
 * @param {number} feet - A finite non-negative length in feet.
 * @returns {number} The equivalent length in meters.
 */
const feetToMeter = (feet) => {
  return feet * 0.3048
}

const meterToFeet = (meter) => {
  return meter / 0.3048
}

export { feetToMeter, meterToFeet }
