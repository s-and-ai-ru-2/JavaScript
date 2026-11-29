# R50-T026 check evidence

Fixtures: (a=2, n=0, m=17) => 1; (a=2, n=10, m=17) => 4.
Independent calculations: 2^0 = 1; 2^10 = 1024 = 4 (mod 17).
Preconditions: source line 10 establishes n === 0; lines 12-15 establish the positive even-exponent branch.

## Focused fixture

Command: `pnpm test -- Maths/test/ModularBinaryExponentiationRecursive.test.js`

```text
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 1ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 2ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 1ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 5ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1375ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1157ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2683ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 6681ms

 Test Files  346 passed (346)
      Tests  11971 passed (11971)
   Start at  16:33:30
   Duration  10.20s (transform 1.38s, setup 14ms, collect 3.00s, tests 16.59s, environment 31ms, prepare 15.53s)

```

## Repository suite

Command: `pnpm test`

```text
 ✓ Conversions/test/LitersToImperialGallons.test.js  (1 test) 3ms
 ✓ Conversions/test/OuncesToKilogram.test.js  (1 test) 1ms
 ✓ Conversions/test/LitersToUSGallons.test.js  (1 test) 2ms
 ✓ Bit-Manipulation/test/LogTwo.test.js  (99 tests) 5ms
 ✓ Project-Euler/test/Problem005.test.js  (3 tests) 1513ms
 ✓ Project-Euler/test/Problem012.test.js  (1 test) 1254ms
 ✓ Project-Euler/test/Problem014.test.js  (3 tests) 2766ms
 ✓ Project-Euler/test/Problem044.test.js  (4 tests) 6975ms

 Test Files  346 passed (346)
      Tests  11971 passed (11971)
   Start at  16:33:41
   Duration  10.51s (transform 1.03s, setup 9ms, collect 2.67s, tests 18.55s, environment 36ms, prepare 14.98s)

```

Tools: Node v24.22.3; pnpm 11.25.0
