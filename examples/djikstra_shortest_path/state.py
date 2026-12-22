from typing import Dict, List

from explorateur import BaseState

if __package__:
    from .move import Move
else:
    from move import Move


class SearchContext:
    """Share the graph and finalized distances across state copies."""

    def __init__(self, graph: Dict[int, Dict[int, int]], source: int):
        if any(weight < 0 for edges in graph.values() for weight in edges.values()):
            raise ValueError("Dijkstra requires nonnegative edge weights.")
        self.graph = graph
        self.distances = {source: 0}

    def __deepcopy__(self, memo):
        # Every branch must see the vertices already finalized by the search.
        return self


class State(BaseState):
    def __init__(self, vertex: int, context: SearchContext):
        super().__init__()
        self.vertex = vertex
        self.distance = 0
        self.context = context

    def get_moves(self) -> List[Move]:
        return [
            Move(neighbor, self.distance + weight)
            for neighbor, weight in self.context.graph[self.vertex].items()
            if neighbor not in self.context.distances
        ]

    def execute(self, move: Move) -> bool:
        # A cheaper route to this vertex may have been popped first.
        if move.destination in self.context.distances:
            return False

        # The first route popped for a vertex has the shortest distance.
        self.vertex = move.destination
        self.distance = move.distance
        self.context.distances[self.vertex] = self.distance
        return True

    def is_terminate(self, goal_state=None) -> bool:
        return len(self.context.distances) == len(self.context.graph)

    def get_objective(self) -> float:
        # MinFirst scores the queued move before execute() changes the vertex.
        if self.transition is not None:
            return self.transition.move.distance
        return self.distance

    def __lt__(self, other: "State") -> bool:
        # Use the destination to break ties between equal distances.
        return self.transition.move.destination < other.transition.move.destination

    def __str__(self) -> str:
        return f"{self.id}\nVertex {self.vertex}\nDistance {self.distance}"
