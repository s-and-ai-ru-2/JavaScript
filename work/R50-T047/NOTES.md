# R50-T047 notes

- `isMatrixValid(matrix)` returns a boolean and does not mutate its input. It is
  not exported. `rowEchelon` mutates its argument and returns the same array.
- No external dependencies.

## Hand trace of isMatrixValid

| Input             | numRows | numCols | Row lengths | Result               |
| ----------------- | ------- | ------- | ----------- | -------------------- |
| [[2,4,6],[1,3,5]] | 2       | 3       | 3, 3        | true                 |
| [[5]]             | 1       | 1       | 1           | true                 |
| [[0,2],[1,3]]     | 2       | 2       | 2, 2        | true                 |
| [[1,2],[3]]       | 2       | 2       | 2, 1        | false at row index 1 |

## Hand trace of the reduction

- 2x3: normalize row 0 to [1,2,3]; row 1 minus row 0 gives [0,1,2].
- 1x1: multiply [5] by 1/5 to get [1].
- Zeros: swap rows to [[1,3],[0,2]]; normalize row 1 to [0,1].

## Defect found, not fixed here

`rowEchelon([])` throws a TypeError (reading 'length') instead of
"Input is not a valid 2D matrix.", because `matrix[0].length` runs first.
