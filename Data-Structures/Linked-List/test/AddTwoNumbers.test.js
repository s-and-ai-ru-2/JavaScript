import { AddTwoNumbers } from '../AddTwoNumbers.js'
import { LinkedList, Node } from '../SinglyLinkedList'

describe('AddTwoNumbers', () => {
  it('Check Sum Of Two Linked List', () => {
    const list1 = new LinkedList()
    list1.addFirst(2)
    list1.addLast(4)
    list1.addLast(3)

    const list2 = new LinkedList()
    list2.addFirst(5)
    list2.addLast(6)
    list2.addLast(4)

    const expected = new LinkedList()
    expected.addFirst(7)
    expected.addLast(0)
    expected.addLast(8)

    const addTwoLinkedList = new AddTwoNumbers()
    addTwoLinkedList.solution(list1.headNode, list2.headNode)

    expect(addTwoLinkedList.solutionToArray()).toEqual(expected.get())
  })

  // Builds a list of distinct nodes and returns them in order
  const build = (digits) => {
    const nodes = digits.map((digit) => new Node(digit))
    nodes.forEach((node, i) => (node.next = nodes[i + 1] ?? null))
    return nodes
  }

  const check = (first, second, digits) => {
    const a = build(first)
    const b = build(second)
    const adder = new AddTwoNumbers()
    const head = adder.solution(a[0], b[0])

    // values
    expect(adder.solutionToArray()).toEqual(digits)
    // result links: new nodes, ending in null
    let node = head
    const seen = new Set([...a, ...b])
    for (let i = 0; i < digits.length; i++) {
      expect(seen.has(node)).toBe(false)
      seen.add(node)
      node = node.next
    }
    expect(node).toBe(null)
    // input values and links are untouched
    for (const [nodes, values] of [
      [a, first],
      [b, second]
    ]) {
      expect(nodes.map((n) => n.data)).toEqual(values)
      nodes.forEach((n, i) => expect(n.next).toBe(nodes[i + 1] ?? null))
    }
  }

  // 321 + 654 = 975
  it('should add two three-node lists without changing them', () => {
    check([1, 2, 3], [4, 5, 6], [5, 7, 9])
  })

  // 0 + 0 = 0
  it('should add the smallest supported lists', () => {
    check([0], [0], [0])
  })

  // 999 + 1 = 1000
  it('should carry past the end of the longer list', () => {
    check([9, 9, 9], [1], [0, 0, 0, 1])
  })
})
