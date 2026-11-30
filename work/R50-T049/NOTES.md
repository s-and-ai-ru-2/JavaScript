# R50-T049 notes

- `solution(firstList, secondList)` takes two list heads and returns a new list.
  It does not mutate the inputs. It does rewrite the instance's `dummyNode.next`.
  Dependency: `Node` from SinglyLinkedList.js.
- Input size: m and n are the list lengths. The benchmark uses m = n.
- By analysis: the loop runs max(m, n) times with constant work each time, so
  time and result space are O(max(m, n)). This is the worst-case claim.
- Observation: for m = n the benchmark counts 2n reads of input `data`.
  Timings in results.json are observations only; no pass/fail depends on them.
- Timing covers only `solution`, not startup, list building or checking.
