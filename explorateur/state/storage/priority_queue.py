import heapq
from typing import List, Optional

from explorateur.state.storage.base_storage import BaseStorage
from explorateur.state.base_state import BaseState


# Alternatively, we can use queue.PriorityQueue which is thread-safe
# For single-thread applications, heapq is more efficient
class PriorityQueue(BaseStorage):
    """Class representing a priority queue ordered by an objective value."""

    def __init__(self):
        super().__init__()
        self.storage: List[BaseState] = list()

    @staticmethod
    def _priority(objective: float) -> float:
        return objective

    def insert(self, state: BaseState):
        heapq.heappush(self.storage, (self._priority(state.get_objective()), state))

    def remove(self) -> BaseState:
        """ Removes a state from the priority queue."""
        return heapq.heappop(self.storage)[1]  # the first item is the key

    def is_empty(self) -> bool:
        return len(self.storage) == 0

    def size(self) -> int:
        return len(self.storage)

    def contains(self, state: BaseState) -> Optional[BaseState]:
        """ Returns the state if it is in the priority queue, None otherwise."""
        try:
            return self.storage[self.storage.index(state)]
        except ValueError:
            return None


class MinPriorityQueue(PriorityQueue):
    """Priority queue that removes the state with the lowest objective first."""


class MaxPriorityQueue(PriorityQueue):
    """Priority queue that removes the state with the highest objective first."""

    @staticmethod
    def _priority(objective: float) -> float:
        return -objective
