import json
import sys
from pathlib import Path

from explorateur import Explorateur, ExplorationType, SearchType
from explorateur.utils import run

# Support running the example as a module or directly as a script.
if __package__:
    from .state import MyState, SearchContext
else:
    from state import MyState, SearchContext


def main():
    data_dir = Path(__file__).resolve().parent.parent / "data"
    # The road map gives each city its neighbors and the distance to each one.
    graph = json.loads((data_dir / "romania_graph.json").read_text(encoding="utf-8"))

    # The heuristic estimates the remaining distance to Bucharest.
    # A* assumes nonnegative road costs and an admissible estimate that is zero at the goal.
    heuristic = json.loads((data_dir / "romania_heuristic.json").read_text(encoding="utf-8"))

    context = SearchContext(graph, heuristic, "Arad")
    args = {
        "initial_state": MyState("Arad", context),
        "goal_state": MyState("Bucharest", context),
        "exploration_type": ExplorationType.BestFirst(),
        # The example handles graph duplicates by path cost and can reopen a city.
        "search_type": SearchType.TreeSearch(),
        "is_solution_path": True,
        # A route that revisits a city cannot improve its earlier cost.
        "max_depth": len(graph),
        "max_moves": sys.maxsize,
        "max_runtime": None,
        # View the result at https://dreampuf.github.io/GraphvizOnline/
        "dot_filename": "output.dot",
        "is_verbose": True,
    }
    explorer = Explorateur(is_verbose=args["is_verbose"])
    run(explorer, args)

    assert explorer.solution_state is not None
    assert explorer.solution_state.cost_backward == 418
    assert [state.v for state in reversed(explorer.solution_path)] == [
        "Arad", "Sibiu", "Rimnicu", "Pitesti", "Bucharest"
    ]


if __name__ == "__main__":
    main()

# Example DOT file viewer: https://dreampuf.github.io/GraphvizOnline
