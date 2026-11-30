/*
 Calculate the mathematical properties involving coordinates
 Calculate the Distance Between 2 Points on a 2 Dimensional Plane
 Example: coorDistance(2,2,14,11) will return 15
 Wikipedia reference: https://en.wikipedia.org/wiki/Geographical_distance#Flat-surface_formulae
*/
const sumOfSquares = (dx, dy) => dx * dx + dy * dy

/**
 * Calculate the Euclidean distance between two points on a 2D plane.
 * @param {number} longitude1 - The x/longitude coordinate of the first point.
 * @param {number} latitude1 - The y/latitude coordinate of the first point.
 * @param {number} longitude2 - The x/longitude coordinate of the second point.
 * @param {number} latitude2 - The y/latitude coordinate of the second point.
 * @returns {number} The Euclidean distance between the two points.
 */
const euclideanDistance = (longitude1, latitude1, longitude2, latitude2) => {
  const width = longitude2 - longitude1
  const height = latitude2 - latitude1
  return Math.sqrt(sumOfSquares(width, height))
}

const manhattanDistance = (longitude1, latitude1, longitude2, latitude2) => {
  const width = Math.abs(longitude2 - longitude1)
  const height = Math.abs(latitude2 - latitude1)
  return width + height
}

export { euclideanDistance, manhattanDistance }
