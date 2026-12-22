from explorateur import Explorateur, ExplorationType, SearchType
from explorateur.utils import run

if __package__:
    from .state import SearchContext, State
else:
    from state import SearchContext, State


def main():
    # Directed edges and their travel times. Include vertices with no outgoing edges.
    graph = {1: {2: 1, 4: 4}, 2: {3: 1}, 3: {4: 1}, 4: {}}
    source = 1
    context = SearchContext(graph, source)
    args = {
        "initial_state": State(source, context),
        "goal_state": None,
        "exploration_type": ExplorationType.MinFirst(),
        # Dijkstra finalizes vertices by distance in the shared context.
        "search_type": SearchType.TreeSearch(),
        "is_solution_path": True,
        "max_depth": len(graph),
        # Each vertex is expanded once, so each edge can queue at most one move.
        "max_moves": 1 + sum(len(edges) for edges in graph.values()),
        "max_runtime": None,
        "dot_filename": "output.dot",
        "is_verbose": False,
    }
    explorer = Explorateur()
    run(explorer, args)

    distances = context.distances
    assert distances == {1: 0, 2: 1, 3: 2, 4: 3}
    path = [state.vertex for state in reversed(explorer.solution_path)]
    assert path == [1, 2, 3, 4]
    print("Shortest distances from node 1:", distances)
    print("Path to node 4:", " -> ".join(map(str, path)))
    print("Network delay:", max(distances.values()))


if __name__ == "__main__":
    main()
