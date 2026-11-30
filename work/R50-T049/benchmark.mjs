// Fixed seed, fresh inputs, 5 repetitions per size; checks run outside timing
import { AddTwoNumbers } from '../../Data-Structures/Linked-List/AddTwoNumbers.js'
import { Node } from '../../Data-Structures/Linked-List/SinglyLinkedList.js'

const SEED = 20261130
const SIZES = [1000, 10000, 100000] // n = digits in each input list
const REPS = 5

let state = SEED
const digit = () => {
  state = (state * 48271) % 2147483647
  return state % 10
}

const build = (digits, count) => {
  const dummy = new Node(0)
  let tail = dummy
  for (const value of digits) {
    const node = new Node(value)
    // count reads of data: an operation count that does not depend on timing
    Object.defineProperty(node, 'data', {
      get: () => (count.reads++, value)
    })
    tail.next = node
    tail = node
  }
  return dummy.next
}

const plain = (digits) => {
  const dummy = new Node(0)
  digits.reduce((tail, v) => (tail.next = new Node(v)), dummy)
  return dummy.next
}

const toBigInt = (digits) => BigInt([...digits].reverse().join(''))

let ok = true
const rows = SIZES.map((n) => {
  const times = []
  let reads
  for (let rep = 0; rep < REPS; rep++) {
    const x = Array.from({ length: n }, digit)
    const y = Array.from({ length: n }, digit)
    const first = plain(x)
    const second = plain(y)
    const adder = new AddTwoNumbers()

    const start = process.hrtime.bigint()
    adder.solution(first, second)
    times.push(Number(process.hrtime.bigint() - start) / 1e6)

    const expected = toBigInt(x) + toBigInt(y)
    if (toBigInt(adder.solutionToArray()) !== expected) ok = false

    const count = { reads: 0 }
    new AddTwoNumbers().solution(build(x, count), build(y, count))
    reads = count.reads
    if (reads !== 2 * n) ok = false
  }
  times.sort((p, q) => p - q)
  return {
    n,
    dataReads: reads,
    expectedDataReads: 2 * n,
    medianMs: times[2],
    minMs: times[0],
    maxMs: times[REPS - 1]
  }
})
console.log(
  JSON.stringify({ seed: SEED, reps: REPS, correct: ok, rows }, null, 2)
)
if (!ok) process.exit(1)
