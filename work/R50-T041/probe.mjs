import { ReverseSinglyLinkedList } from '../../Data-Structures/Linked-List/ReverseSinglyLinkedList.js'

const build = (values) => {
  const nodes = values.map((data) => ({ data, next: null }))
  nodes.forEach((node, i) => {
    node.next = nodes[i + 1] || null
  })
  return nodes
}

const walk = (head) => {
  const out = []
  for (let i = 0; head && i < 100; i++) {
    out.push(head.data)
    head = head.next
  }
  return out
}

const solver = new ReverseSinglyLinkedList()
const results = {}

{
  const [a, b, c] = build(['A', 'B', 'C'])
  const head = solver.solution(a)
  results.ordinary = {
    values: walk(head),
    headIsC: head === c,
    cNextIsB: c.next === b,
    bNextIsA: b.next === a,
    aNextIsNull: a.next === null
  }
}

results.empty = { returnsNull: solver.solution(null) === null }

{
  const [a] = build(['A'])
  const head = solver.solution(a)
  results.single = {
    values: walk(head),
    headIsA: head === a,
    aNextIsNull: a.next === null
  }
}

{
  const [first, second, third] = build([1, 1, 2])
  const head = solver.solution(first)
  results.repeated = {
    values: walk(head),
    headIsThird: head === third,
    thirdNextIsSecond: third.next === second,
    secondNextIsFirst: second.next === first,
    firstNextIsNull: first.next === null
  }
}

console.log(JSON.stringify(results))
