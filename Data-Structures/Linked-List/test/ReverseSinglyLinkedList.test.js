import { ReverseSinglyLinkedList } from '../ReverseSinglyLinkedList'
import { Node } from '../SinglyLinkedList'

/**
 * Builds a singly linked list from values and returns the node objects
 * in order, so tests can check node identity and links, not just values.
 */
const buildNodes = (values) => {
  const nodes = values.map((value) => new Node(value))
  nodes.forEach((node, i) => {
    node.next = nodes[i + 1] || null
  })
  return nodes
}

/** Walks a list from head and returns the values (capped to avoid cycles). */
const collectValues = (head) => {
  const values = []
  for (let i = 0; head && i < 100; i++) {
    values.push(head.data)
    head = head.next
  }
  return values
}

describe('ReverseSinglyLinkedList', () => {
  it('Reverse a Number Represented as Linked List', () => {
    const headNode = new Node(3)
    headNode.next = new Node(4)
    headNode.next.next = new Node(1)
    const expected = new Node(1)
    expected.next = new Node(4)
    expected.next.next = new Node(3)
    const reverseSinglyLinkedList = new ReverseSinglyLinkedList()
    expect(reverseSinglyLinkedList.solution(headNode)).toEqual(expected)
  })

  it('reverses A->B->C into C->B->A: returned values', () => {
    const [a] = buildNodes(['A', 'B', 'C'])
    const result = new ReverseSinglyLinkedList().solution(a)
    expect(collectValues(result)).toEqual(['C', 'B', 'A'])
  })

  it('reverses A->B->C in place: every node link is rewritten', () => {
    const [a, b, c] = buildNodes(['A', 'B', 'C'])
    const result = new ReverseSinglyLinkedList().solution(a)
    expect(result).toBe(c)
    expect(c.next).toBe(b)
    expect(b.next).toBe(a)
    expect(a.next).toBeNull()
  })

  it('returns null for an empty list', () => {
    expect(new ReverseSinglyLinkedList().solution(null)).toBeNull()
  })

  it('returns the same node for a single-node list', () => {
    const [a] = buildNodes(['A'])
    const result = new ReverseSinglyLinkedList().solution(a)
    expect(result).toBe(a)
    expect(a.next).toBeNull()
    expect(a.data).toBe('A')
  })

  it('keeps equal-valued nodes distinct: 1->1->2 becomes 2->1->1', () => {
    const [first, second, third] = buildNodes([1, 1, 2])
    const result = new ReverseSinglyLinkedList().solution(first)
    expect(collectValues(result)).toEqual([2, 1, 1])
    // Identity checks: a value-only comparison cannot tell the two 1s apart
    expect(result).toBe(third)
    expect(third.next).toBe(second)
    expect(second.next).toBe(first)
    expect(first.next).toBeNull()
  })

  it('reversing twice restores the original order and links', () => {
    const [a, b, c] = buildNodes(['A', 'B', 'C'])
    const solver = new ReverseSinglyLinkedList()
    const restored = solver.solution(solver.solution(a))
    expect(restored).toBe(a)
    expect(a.next).toBe(b)
    expect(b.next).toBe(c)
    expect(c.next).toBeNull()
  })
})
