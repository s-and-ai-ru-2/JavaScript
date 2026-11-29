# R50-T029 check evidence

Fixtures: [[true]] => [[0]]; ordinary 3x3 board with mines at (0,0) and (1,1) => [[1,2,1],[2,1,1],[1,1,1]]. Preconditions: Search/Minesweeper.js:20-22 iterate rows and cells; lines 24-32 bound each cell's neighbor scan to at most 3x3 positions and exclude the cell itself at line 27.

## Focused fixtures

Command: `pnpm test -- Search/test/Minesweeper.test.js`

```text
 ✓ Maths/test/Factors.test.js  (6 tests) 1ms
 ✓ Backtracking/tests/GenerateParentheses.test.js  (1 test) 2ms
 ✓ Project-Euler/test/Problem019.test.js  (1 test) 2ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 2ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 5ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1468ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1267ms
 ✓ Maths/test/ShorsAlgorithm.test.js  (10 tests) 5681ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2830ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 6847ms

 Test Files  346 passed (346)
      Tests  11971 passed (11971)
   Start at  16:41:45
   Duration  10.38s (transform 1.55s, setup 12ms, collect 3.29s, tests 21.83s, environment 34ms, prepare 15.56s)

```

## Scaling experiment

Command: `node work/R50-T029/benchmark.mjs`

```text
{
  "node": "v24.22.3",
  "seedPolicy": "LCG; one deterministic seed per size and repetition",
  "results": [
    {
      "size": "64x64",
      "cells": 4096,
      "repetitions": 5,
      "medianMs": 0.267,
      "rangeMs": [
        0.189,
        0.64
      ],
      "allCorrect": true
    },
    {
      "size": "128x128",
      "cells": 16384,
      "repetitions": 5,
      "medianMs": 0.803,
      "rangeMs": [
        0.79,
        0.912
      ],
      "allCorrect": true
    },
    {
      "size": "256x256",
      "cells": 65536,
      "repetitions": 5,
      "medianMs": 3.171,
      "rangeMs": [
        3.031,
        3.683
      ],
      "allCorrect": true
    }
  ]
}
```

## Repository suite

Command: `pnpm test`

```text
 ✓ Maths/test/Factors.test.js  (6 tests) 2ms
 ✓ Backtracking/tests/GenerateParentheses.test.js  (1 test) 2ms
 ✓ Project-Euler/test/Problem019.test.js  (1 test) 2ms
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 1ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 1ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 6ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1625ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1351ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2978ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 7246ms
 ✓ Maths/test/ShorsAlgorithm.test.js  (10 tests) 11999ms

 Test Files  346 passed (346)
      Tests  11971 passed (11971)
   Start at  16:41:56
   Duration  14.45s (transform 1.24s, setup 14ms, collect 3.01s, tests 29.41s, environment 41ms, prepare 15.32s)

```

Tools: Node v24.22.3; pnpm 11.25.0
