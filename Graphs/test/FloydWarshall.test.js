import { FloydWarshall } from '../FloydWarshall'

// Preconditions: dist is indexed as an n x n array, with n = dist.length
// (Graphs/FloydWarshall.js lines 14 and 18). Zero diagonal, Infinity = no edge.
describe('FloydWarshall', () => {
  it('should return [[0]] for a single vertex', () => {
    expect(FloydWarshall([[0]])).toEqual([[0]])
  })

  // No-path case: the comparison on line 18 is false (Infinity > Infinity)
  it('should keep Infinity when there is no path, then work again', () => {
    const dist = [
      [0, Infinity],
      [Infinity, 0]
    ]
    const result = FloydWarshall(dist)
    expect(result).toBe(dist)
    expect(dist).toEqual([
      [0, Infinity],
      [Infinity, 0]
    ])

    expect(
      FloydWarshall([
        [0, 7],
        [7, 0]
      ])
    ).toEqual([
      [0, 7],
      [7, 0]
    ])
  })

  // Edges: 1-2 (1), 1-3 (2), 3-4 (1)
  it('should find shortest distances in a four vertex graph', () => {
    const dist = [
      [0, 1, 2, Infinity],
      [1, 0, Infinity, Infinity],
      [2, Infinity, 0, 1],
      [Infinity, Infinity, 1, 0]
    ]
    expect(FloydWarshall(dist)).toEqual([
      [0, 1, 2, 3],
      [1, 0, 3, 4],
      [2, 3, 0, 1],
      [3, 4, 1, 0]
    ])
  })
})
