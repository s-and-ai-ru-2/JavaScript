import { BinaryHeap, minHeapComparator } from '../BinaryHeap'

describe('BinaryHeap', () => {
  it('executes the documented min-heap walkthrough', () => {
    // Smallest valid fixture: one inserted item remains the root and is extracted unchanged.
    const singleValueHeap = new BinaryHeap(minHeapComparator)
    singleValueHeap.insert(1)
    expect(singleValueHeap.heap).toEqual([1])
    expect(singleValueHeap.extractTop()).toBe(1)

    // Ordinary fixture, documented above: inserting 1 causes the decisive bubble-up transition.
    const minHeap = new BinaryHeap(minHeapComparator)
    ;[4, 3, 6, 1].forEach((value) => minHeap.insert(value))
    expect(minHeap.heap).toEqual([1, 3, 6, 4])
    minHeap.insert(8)
    minHeap.insert(2)
    expect(minHeap.heap).toEqual([1, 3, 2, 4, 8, 6])
    expect(minHeap.extractTop()).toBe(1)
    expect(minHeap.heap).toEqual([2, 3, 6, 4, 8])
  })

  describe('MinHeap', () => {
    let minHeap

    beforeEach(() => {
      // Initialize a MinHeap
      minHeap = new BinaryHeap(minHeapComparator)
      minHeap.insert(4)
      minHeap.insert(3)
      minHeap.insert(6)
      minHeap.insert(1)
      minHeap.insert(8)
      minHeap.insert(2)
    })

    it('should initialize a heap from an input array', () => {
      // Check if the heap is initialized correctly
      expect(minHeap.heap).toEqual([1, 3, 2, 4, 8, 6])
    })

    it('should show the top value in the heap', () => {
      // Check if the top value is as expected
      const minValue = minHeap.peek()
      expect(minValue).toEqual(1)
    })

    it('should remove and return the top value in the heap', () => {
      // Check if the top value is removed correctly
      const minValue = minHeap.extractTop()
      expect(minValue).toEqual(1)
      expect(minHeap.heap).toEqual([2, 3, 6, 4, 8])
    })

    it('should handle insertion of duplicate values', () => {
      // Check if the heap handles duplicate values correctly
      minHeap.insert(2)
      expect(minHeap.heap).toEqual([1, 3, 2, 4, 8, 6, 2])
    })

    it('should handle an empty heap', () => {
      // Check if an empty heap behaves as expected
      const emptyHeap = new BinaryHeap(minHeapComparator)
      expect(emptyHeap.peek()).toBeUndefined()
      expect(emptyHeap.extractTop()).toBeUndefined()
    })

    it('should handle extracting all elements from the heap', () => {
      // Check if all elements can be extracted in the correct order
      const extractedValues = []
      while (!minHeap.empty()) {
        extractedValues.push(minHeap.extractTop())
      }
      expect(extractedValues).toEqual([1, 2, 3, 4, 6, 8])
    })

    it('should insert elements in ascending order', () => {
      // Check if elements are inserted in ascending order
      const ascendingHeap = new BinaryHeap(minHeapComparator)
      ascendingHeap.insert(4)
      ascendingHeap.insert(3)
      ascendingHeap.insert(2)
      ascendingHeap.insert(1)
      expect(ascendingHeap.extractTop()).toEqual(1)
      expect(ascendingHeap.extractTop()).toEqual(2)
      expect(ascendingHeap.extractTop()).toEqual(3)
      expect(ascendingHeap.extractTop()).toEqual(4)
    })
  })
})
