# R50-T030 check evidence

Fixtures: ('a','a') => true; ('ab','eidab') => true because the final length-two window is 'ab'. Source preconditions: function signature and length guard at lines 15-16; initial window counts at 21-24; sliding window and count update at 26-34, especially line 32.

## Focused fixtures

Command: `pnpm test -- Dynamic-Programming/Sliding-Window/test/PermutationinString.test.js`

```text
 ✓ String/test/Upper.test.js  (1 test) 2ms
 ✓ Maths/test/Factors.test.js  (6 tests) 3ms
 ✓ Backtracking/tests/GenerateParentheses.test.js  (1 test) 1ms
 ✓ Project-Euler/test/Problem019.test.js  (1 test) 2ms
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 1ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 2ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 3ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1513ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1262ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2719ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 6835ms

 Test Files  346 passed (346)
      Tests  11971 passed (11971)
   Start at  16:41:00
   Duration  10.41s (transform 1.53s, setup 16ms, collect 3.19s, tests 19.49s, environment 30ms, prepare 15.43s)

```

## Mutation experiment

Command: `node work/R50-T030/mutation-check.mjs`

```text
{
  "input": [
    "ab",
    "eidab"
  ],
  "expected": true,
  "originalResult": true,
  "mutant": "s2Set[c2] += 2",
  "mutantResult": false,
  "detected": true
}
```

## Repository suite

Command: `pnpm test`

```text
 ✓ Maths/test/ModularBinaryExponentiationRecursive.test.js  (1 test) 2ms
 ✓ Maths/test/Factors.test.js  (6 tests) 2ms
 ✓ Backtracking/tests/GenerateParentheses.test.js  (1 test) 1ms
 ✓ Project-Euler/test/Problem019.test.js  (1 test) 3ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 2ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 5ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1542ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1271ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2840ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 7073ms

 Test Files  346 passed (346)
      Tests  11971 passed (11971)
   Start at  16:41:10
   Duration  10.64s (transform 1.25s, setup 8ms, collect 2.90s, tests 17.94s, environment 36ms, prepare 15.85s)

```

Tools: Node v24.22.3; pnpm 11.25.0
