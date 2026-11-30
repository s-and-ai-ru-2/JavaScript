# R50-T048 notes

- `FloydWarshall(dist)` mutates `dist` and returns the same array.
- No external dependencies, and no throw statement of its own.
- Chosen path: the absent result. Line 16 before the change (line 18 after):
  `if (dist[i][j] > dist[i][k] + dist[k][j])` is false for unreachable pairs,
  so they stay Infinity. Smallest input with such a pair: two vertices, no edge.
- Test comments cite line numbers in the final source file.
