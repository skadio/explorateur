from typing import NamedTuple


class ExplorationType(NamedTuple):

    class MinFirst(NamedTuple):
        # _storage: _Storage = _Storage.MinPriorityQueue()
        pass

    class MaxFirst(NamedTuple):
        # _storage: _Storage = _Storage.MaxPriorityQueue()
        pass

    class BreadthFirst(NamedTuple):
        # _storage: _Storage = _Storage.Queue()
        pass

    class DepthFirst(NamedTuple):
        # _storage: _Storage = _Storage.Stack()
        pass
