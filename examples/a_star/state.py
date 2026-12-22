from itertools import count
from typing import Dict, List, Optional

from explorateur import BaseState
if __package__:
    from .move import MyMove
else:
    from move import MyMove


class SearchContext:
    """Share the road map and the best known path costs within one search."""

    def __init__(self, graph: Dict[str, Dict[str, int]], heuristic: Dict[str, int], start: str):
        self.graph = graph
        self.heuristic = heuristic
        self.best_cost = {start: 0}
        self.move_order = count()

    def __deepcopy__(self, memo):
        # Explorateur copies states for each move, but every branch needs the same cost table.
        return self


class MyState(BaseState):
    """Represent the current city and the cost of reaching it."""

    def __init__(self, v: str, context: SearchContext):
        # BaseState initializes the ID and transition used by Explorateur.
        super().__init__()
        self.v = v
        self.context = context
        self.cost_backward = 0

    def get_moves(self) -> List[MyMove]:
        """Offer moves to neighboring cities when they improve the known path cost."""
        moves = []
        for neighbor, road_cost in self.context.graph[self.v].items():
            path_cost = self.cost_backward + road_cost
            best_cost = self.context.best_cost.get(neighbor)
            if best_cost is not None and path_cost >= best_cost:
                continue

            # A cheaper path can replace a queued arrival or reopen an expanded city.
            self.context.best_cost[neighbor] = path_cost
            moves.append(MyMove(neighbor, path_cost, next(self.context.move_order)))
        return moves

    def is_terminate(self, goal_state: Optional["MyState"]) -> bool:
        return goal_state is not None and self.v == goal_state.v

    # Check whether a state is the solution/termination
    def is_terminate(self, goal_state: 'MyState') -> bool:
        if goal_state:
            return self.v == goal_state.v
        return False

    # Execute the move on the state, return success flag
    def execute(self, move: MyMove) -> bool:
        # A cheaper route may have superseded this entry while it waited in the heap.
        if move.path_cost != self.context.best_cost[move.u]:
            return False

        # Materialize the destination of the move selected by the heap.
        self.v = move.u
        self.cost_backward = move.path_cost
        return True

    def get_objective(self) -> float:
        """Return f(n) = g(n) + h(n), the path cost plus the estimated remaining cost."""
        # BestFirst scores the copy before execute() changes its city. The engine has
        # already attached the pending move in _transition, so score its destination.
        if self._transition is not None:
            move = self._transition.move
            return move.path_cost + self.context.heuristic[move.u]
        return self.cost_backward + self.context.heuristic[self.v]

    def __lt__(self, other: "MyState") -> bool:
        # The heap compares pending state copies when their priorities tie.
        return self._transition.move.order < other._transition.move.order

    def __str__(self) -> str:
        """Label the city and its costs in logs and DOT nodes."""
        remaining = self.context.heuristic[self.v]
        return (
            f"{self.id}\n{self.v}"
            f"\nBackward Cost {self.cost_backward}"
            f"\nForward Cost {remaining}"
            f"\nTotal Cost {self.cost_backward + remaining}"
        )
