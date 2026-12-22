import unittest

from explorateur import Explorateur, ExplorationType, SearchType
from examples.djikstra_shortest_path.state import SearchContext, State


def _search(graph, source):
    context = SearchContext(graph, source)
    explorer = Explorateur()
    found = explorer.search(
        State(source, context),
        exploration_type=ExplorationType.MinFirst(),
        search_type=SearchType.TreeSearch(),
        max_depth=len(graph),
    )
    return found, context.distances, explorer.solution_path


class DijkstraTest(unittest.TestCase):
    def test_shorter_route_wins_over_an_expensive_pending_route(self):
        graph = {1: {2: 1, 4: 4}, 2: {3: 1}, 3: {4: 1}, 4: {5: 3}, 5: {}}

        found, distances, path = _search(graph, source=1)

        # The direct route to vertex 4 is popped after its shorter route is finalized.
        self.assertTrue(found)
        self.assertEqual(distances, {1: 0, 2: 1, 3: 2, 4: 3, 5: 6})
        self.assertEqual([state.vertex for state in reversed(path)], [1, 2, 3, 4, 5])

    def test_unreachable_vertex_has_no_finalized_distance(self):
        graph = {1: {2: 1}, 2: {}, 3: {}}

        found, distances, path = _search(graph, source=1)

        self.assertFalse(found)
        self.assertEqual(distances, {1: 0, 2: 1})
        self.assertIsNone(path)
