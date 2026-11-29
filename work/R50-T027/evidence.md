# R50-T027 check evidence

Fixtures: single input [1] => heap [1], extract 1; ordinary input [4, 3, 6, 1, 8, 2] => intermediate [1, 3, 6, 4], final [1, 3, 2, 4, 8, 6], extraction 1, remaining [2, 3, 6, 4, 8].
Preconditions: source lines 10-14 specify the public constructor and insert operation; line 39 establishes bubble-up ordering; lines 75-83 establish extract and sink-down behavior.

## Focused example

Command: `pnpm test -- Data-Structures/Heap/test/BinaryHeap.test.js`

```text
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 1ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 1ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 2ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 3ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1415ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1138ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2676ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 6846ms

 Test Files  346 passed (346)
      Tests  11971 passed (11971)
   Start at  16:35:53
   Duration  10.37s (transform 1.16s, setup 11ms, collect 2.89s, tests 16.91s, environment 39ms, prepare 15.56s)

```

## Repository suite

Command: `pnpm test`

```text
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 1ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 1ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 1ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 5ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1449ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1189ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2761ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 6800ms

 Test Files  346 passed (346)
      Tests  11971 passed (11971)
   Start at  16:36:04
   Duration  10.25s (transform 1.19s, setup 13ms, collect 2.93s, tests 16.92s, environment 30ms, prepare 14.97s)

```

Tools: Node v24.22.3; pnpm 11.25.0
