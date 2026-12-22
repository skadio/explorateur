import unittest

from explorateur import Explorateur, ExplorationType, SearchType
from examples.a_star.state import MyState, SearchContext


def _search(graph, heuristic, start, goal):
    context = SearchContext(graph, heuristic, start)
    explorer = Explorateur()
    explorer.search(
        MyState(start, context),
        goal_state=MyState(goal, context),
        exploration_type=ExplorationType.BestFirst(),
        search_type=SearchType.TreeSearch(),
        max_depth=len(graph),
    )
    return explorer


class AStarExampleTest(unittest.TestCase):
    def test_cheaper_goal_can_replace_the_first_discovered_goal(self):
        graph = {"S": {"G": 10, "A": 1}, "A": {"G": 1}, "G": {}}

        result = _search(graph, dict.fromkeys(graph, 0), "S", "G")

        self.assertEqual(result.solution_state.cost_backward, 2)
        self.assertEqual([state.v for state in reversed(result.solution_path)], ["S", "A", "G"])

    def test_cheaper_path_reopens_an_expanded_city(self):
        graph = {"S": {"A": 3, "B": 1}, "A": {"G": 3}, "B": {"A": 1}, "G": {}}
        # Admissible but inconsistent on B -> A, so A is expanded first at cost 3.
        heuristic = {"S": 0, "A": 0, "B": 4, "G": 0}

        result = _search(graph, heuristic, "S", "G")

        self.assertEqual(result.solution_state.cost_backward, 5)
        self.assertEqual(
            [state.v for state in reversed(result.solution_path)], ["S", "B", "A", "G"]
        )

    def test_equal_priorities_follow_insertion_order(self):
        graph = {"S": {"B": 1, "A": 1}, "A": {"G": 1}, "B": {"G": 1}, "G": {}}

        result = _search(graph, dict.fromkeys(graph, 0), "S", "G")

        self.assertEqual([state.v for state in reversed(result.solution_path)], ["S", "B", "G"])

    def test_stale_entry_is_discarded(self):
        graph = {"S": {"A": 3, "B": 1}, "A": {}, "B": {"A": 1}, "G": {}}

        result = _search(graph, dict.fromkeys(graph, 0), "S", "G")

        self.assertIsNone(result.solution_state)
        self.assertEqual(result.num_failed_decisions, 1)
