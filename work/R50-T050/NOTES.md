# R50-T050 notes

- `armstrongNumber(num)` returns a boolean. No mutation, no dependencies.
- Precondition: line 12 returns false for non-numbers and values below 0.
- Mutant (temporary copy only): `num < 0` -> `num <= 0`.
- Smallest input that separates them: 0. Original: 0^1 = 0, so true.
  Mutant: false.
- The three tests that existed before all pass against this mutant.
