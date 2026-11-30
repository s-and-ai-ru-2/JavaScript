/**
 * This class represents a circle and can calculate its perimeter and area.
 * Deterministic and pure: relies on zero external state, randomness, clock, or I/O
 * (only `this.radius` and `Math.PI`) and never mutates instance properties during queries.
 * Smallest non-negative valid input: `radius = 0` (`perimeter() === 0`, `area() === 0`).
 * Ordinary input example: `radius = 3` (`perimeter() === 6 * Math.PI`, `area() === 9 * Math.PI`).
 * https://en.wikipedia.org/wiki/Circle
 * @constructor
 * @param {number} radius - The non-negative radius of the circle.
 */
export default class Circle {
  constructor(radius) {
    this.radius = radius
  }

  perimeter = () => {
    return this.radius * 2 * Math.PI
  }

  area = () => {
    return Math.pow(this.radius, 2) * Math.PI
  }
}
