# R50-T046 notes

- Function: `lucas(index)`. Returns a Number.
- No mutation of caller data and no external dependencies.
- Preconditions: line 18 rejects negative values, line 21 rejects decimals
  (line numbers are the same before and after the change).
- Refactor: `a`, `b` and `temp` became the pair `current`, `next`, advanced in
  one statement. The order of additions is unchanged.
