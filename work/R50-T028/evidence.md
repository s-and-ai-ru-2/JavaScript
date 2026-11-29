# R50-T028 check evidence

Empty fixture: new graph => []; follow-up input with edge (1,2) and isolated node 3 => ['1','3']. Ordinary input with edges (1,2), (3,4), (3,5) => ['1','3'].
Preconditions: constructor initializes connections at Graphs/ConnectedComponents.js:3-5; connectedComponents iterates nodes at lines 47-51 and returns the result at line 52. addEdge creates absent nodes at lines 14-19.

## Focused fixtures

Command: `pnpm test -- Graphs/test/ConnectedComponents.test.js`

```text
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 2ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 4ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1359ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1166ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2679ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 6757ms

 Test Files  347 passed (347)
      Tests  11972 passed (11972)
   Start at  16:37:10
   Duration  10.22s (transform 1.09s, setup 14ms, collect 2.91s, tests 16.34s, environment 33ms, prepare 15.29s)

```

## Repository suite

Command: `pnpm test`

```text
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test)
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 1ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 1ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 4ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1519ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1215ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2757ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 6900ms

 Test Files  347 passed (347)
      Tests  11972 passed (11972)
   Start at  16:37:20
   Duration  10.34s (transform 1.23s, setup 13ms, collect 2.94s, tests 16.73s, environment 32ms, prepare 15.47s)

```

Tools: Node v24.22.3; pnpm 11.25.0
