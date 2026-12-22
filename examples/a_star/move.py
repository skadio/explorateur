from explorateur import BaseMove


class MyMove(BaseMove):
    """A candidate route to a neighboring city.

    A* computes its priority as path_cost plus the heuristic for that city.

    A move stores its destination and two values.
    `path_cost` is the total road cost from the start to that destination,
        which A* uses to detect superseded routes.
    `order` breaks ties so moves with equal priority run in the order they were generated.
    The heap priority is computed as `path_cost + heuristic[destination]`
    """

    def __init__(self, u: str, path_cost: int, order: int):
        self.u = u
        # Total road cost from the start to this destination, including this move.
        self.path_cost = path_cost
        # Break ties between equal priorities in the order moves were generated.
        self.order = order

    def __str__(self) -> str:
        """Use the destination city as the DOT edge label."""
        return str(self.u)
