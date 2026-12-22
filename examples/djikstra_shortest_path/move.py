from explorateur import BaseMove


class Move(BaseMove):
    """A tentative route to a neighboring vertex."""

    def __init__(self, destination: int, distance: int):
        self.destination = destination
        # Total distance from the source, including this edge.
        self.distance = distance

    def __str__(self) -> str:
        return str(self.destination)
