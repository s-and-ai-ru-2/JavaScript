/** A LinkedList based solution to reverse a number
Problem Statement: Given a number such that each of its digit is stored in a singly linked list. Reverse the linked list and return the head of the linked list Link for the Problem: https://leetcode.com/problems/reverse-linked-list/ */

/**
 * Reverses a singly linked list.
 *
 * Contract:
 * - Input: the head node of a list (an object with a `next` link), or `null`.
 * - Returns: the new head, which is the old tail. `null` for an empty list.
 * - Mutation: reverses in place. Every node's `next` is rewritten, the old
 *   head ends up with `next === null`, and no new nodes are created.
 * - Dependencies: none.
 */
class ReverseSinglyLinkedList {
  /**
   * @param {{next: object|null}|null} head Head node of the list to reverse.
   * @returns {{next: object|null}|null} Head node of the reversed list.
   */
  solution(head) {
    let prev = null
    let next = null
    while (head) {
      next = head.next
      head.next = prev
      prev = head
      head = next
    }
    return prev
  }
}
export { ReverseSinglyLinkedList }
