import { GraphUnweightedUndirectedAdjacencyList } from '../ConnectedComponents'

describe('GraphUnweightedUndirectedAdjacencyList.connectedComponents', () => {
  it('returns an empty result for an empty graph and remains usable afterward', () => {
    const graph = new GraphUnweightedUndirectedAdjacencyList()

    // The empty graph satisfies the constructor's empty connections precondition (source line 4).
    // The loop at source line 47 has no nodes to visit, so the explicit result is [].
    expect(graph.connectedComponents()).toEqual([])
    expect(graph.connections).toEqual({})

    // Successful follow-up call proves the empty result did not damage caller-owned state.
    graph.addEdge(1, 2)
    graph.addNode(3)
    expect(graph.connectedComponents()).toEqual(['1', '3'])
  })

  it('returns one representative for each ordinary connected component', () => {
    const graph = new GraphUnweightedUndirectedAdjacencyList()
    graph.addEdge(1, 2)
    graph.addEdge(3, 4)
    graph.addEdge(3, 5)

    // addEdge creates each node (source lines 14-19); the result loop starts at source line 47.
    expect(graph.connectedComponents()).toEqual(['1', '3'])
  })
})
