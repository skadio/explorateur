---
name: explorateur
description: Formulate and solve general-purpose problems as state-space searches with the Explorateur Python library. Use when applying Explorateur to a problem expressible as an initial state, moves, and a goal or stopping condition, including planning, scheduling, configuration, puzzles, pathfinding, constraint satisfaction, and optimization. Also use when implementing or debugging Explorateur models, shared search contexts, strategies, objectives, results, or DOT output.
---

# Solve problems with Explorateur

Explorateur is a general-purpose problem-solving library built around search.
Use it to explore a problem's possible states when the problem can be expressed
as an initial state, moves between states, and a goal or stopping condition.
The user supplies those problem-specific definitions; Explorateur drives the
search. Add an objective or other bookkeeping only when the problem and chosen
strategy require them.

This model applies to many domains, including planning, scheduling, puzzles,
configuration, pathfinding, constraint satisfaction, and optimization.
Backtracking, Dijkstra, A*, and branch and bound are examples of algorithms
that can be implemented with Explorateur, not its purpose or a limit on the
problems it can express. Choose a formulation suited to the user's problem
rather than forcing it into one of those examples.

Check the project's installed Explorateur version and dependency conventions
before changing dependencies. This guide describes the API in the repository
with `MinFirst` and `MaxFirst`; older releases may expose a different API.
This skill does not provide a CLI or install the library.

## Workflow

1. Model the problem as an initial state, possible moves, and a goal or
   stopping condition. Identify constraints, expected results, whether
   revisiting states matters, and any objective or shared search context.
2. Implement subclasses of `BaseState` and `BaseMove`, choose exploration and
   search types suited to the problem, and call `Explorateur.search()`.
3. Bound the search with appropriate `max_depth`, `max_moves`, and
   `max_runtime`; write focused tests for the model and expected result.
4. Inspect the returned boolean, solution state/path, statistics, and optional
   DOT output. Report limits and assumptions; do not infer optimality solely
   from finding a solution.

## Select strategies

| Exploration type | Use |
| --- | --- |
| `ExplorationType.DepthFirst()` | Backtracking and depth-oriented exploration. |
| `ExplorationType.BreadthFirst()` | Explore by depth; useful for unweighted shortest-depth paths. |
| `ExplorationType.MinFirst()` | Explore smaller objective values first, e.g. path cost or an A* score. |
| `ExplorationType.MaxFirst()` | Explore larger objective values first; return the natural, non-negated objective. |

Use `SearchType.TreeSearch()` when repeated states or alternative paths must
remain eligible. Use `SearchType.GraphSearch()` only when equal states can
safely be treated as already visited; supply compatible `__eq__` and `__hash__`
based on stable problem identity. Graph search does not implement a general
best-cost update or reopen policy. For weighted shortest paths, design and
test duplicate handling rather than assuming ordinary visited-state pruning is
correct.

## Implement the model

Import the public API from `explorateur`: `Explorateur`, `BaseState`,
`BaseMove`, `ExplorationType`, and `SearchType`.

- `BaseMove`: implement `__init__()` and `__str__()`.
- `BaseState`: call `super().__init__()` and implement `get_moves()` returning
  an ordered list, `execute(move)` mutating the state and returning success,
  `is_terminate(goal_state)` returning a boolean, and `__str__()`. The
  predicate decides whether a solution has been reached; passing `goal_state`
  does not replace implementing it.
- The engine deep-copies the root and a state for each pending move. Keep
  branch-specific data copy-safe. Share search-wide context deliberately as
  described below.
- Return a fresh list from `get_moves()`: depth-first search reverses the list
  in place to preserve the supplied move order.
- `MinFirst` and `MaxFirst` require a numeric `get_objective()`. The engine
  scores a copied state **before** `execute()` applies its pending move. If
  priority depends on the successor, calculate it using
  `self.transition.move` when `self.transition` is not `None`; handle the
  initial state as well. See the A* or Dijkstra example.
- The priority queue compares state objects on equal objectives. Implement
  `__lt__` with a consistent tie-breaker for pending states, and test equal
  priorities. Do not rely on implicit insertion ordering.

For example, if each pending move stores its numeric successor `priority` and
an `order` assigned uniquely within the search, a state can implement:

```python
def get_objective(self):
    if self.transition is not None:
        return self.transition.move.priority
    return self.initial_priority

def __lt__(self, other):
    return self.transition.move.order < other.transition.move.order
```

Compute each move's priority and order when producing it, and keep the order
source shared across copied branches if insertion-order ties are desired. The
heap compares pending states, so their transitions exist. Adapt the scoring to
the problem; the engine does not calculate successor costs automatically.

## Shared search context

Some problems need data shared by every state: for example, one copy of an
input graph, heuristic values, a global best-known solution, or search-wide
bookkeeping. Attach a context object to the initial state so its methods can
read it as the search progresses. A context is optional; simple problems can
store everything directly in the state.

The engine uses `copy.deepcopy()` for the initial state and successor states.
An ordinary context attribute is therefore copied too. To intentionally keep
one context shared across those copies, implement `__deepcopy__(self, memo)` on
the context and return `self`, as in the runnable example below. State copies
then share `state.context`, while normal branch-specific fields are still
copied. The A* and Dijkstra examples use this pattern for their input data and
search-wide bookkeeping.

Treat shared input as read-only unless mutation is intentional. A mutable
context is visible to every branch, including after a move fails; it is not
automatically rolled back. Keep assignments and other branch-local data on the
state instead, and explicitly design and test any shared caches, incumbent
solutions, or pruning rules. Create a fresh context or reset its mutable data
for an independent search; do not assume shared mutable contexts are
thread-safe.

## Minimal runnable model

This breadth-first tree search finds a path from 0 to 3 by adding 1 or 2.
It uses an optional shared context for the target and available moves. Replace
the domain logic with the user's problem.

```python
from explorateur import BaseMove, BaseState, Explorateur, ExplorationType, SearchType


class SearchContext:
    def __init__(self, target, amounts):
        self.target = target
        self.amounts = tuple(amounts)

    def __deepcopy__(self, memo):
        return self


class Add(BaseMove):
    def __init__(self, amount):
        self.amount = amount

    def __str__(self):
        return f"+{self.amount}"


class Counter(BaseState):
    def __init__(self, value, context):
        super().__init__()
        self.value = value
        self.context = context

    def get_moves(self):
        if self.value >= self.context.target:
            return []
        return [Add(amount) for amount in self.context.amounts]

    def execute(self, move):
        self.value += move.amount
        return self.value <= self.context.target

    def is_terminate(self, goal_state):
        return self.value == self.context.target

    def __str__(self):
        return str(self.value)


context = SearchContext(target=3, amounts=(1, 2))
initial = Counter(0, context)
explorer = Explorateur()
found = explorer.search(
    initial,
    exploration_type=ExplorationType.BreadthFirst(),
    search_type=SearchType.TreeSearch(),
    max_depth=3,
    max_moves=20,
)
assert found
assert [state.value for state in reversed(explorer.solution_path)] == [0, 1, 3]
assert all(state.context is context for state in explorer.solution_path)
assert initial.value == 0
```

For informed search, add `get_objective()` and tie handling to the model;
simply switching the exploration type on this example is insufficient.

## Run and interpret the search

```python
from explorateur import Explorateur, ExplorationType, SearchType

explorer = Explorateur()
found = explorer.search(
    initial_state,  # a user-defined BaseState instance
    goal_state=goal_state,  # a BaseState instance or None
    exploration_type=ExplorationType.MinFirst(),
    search_type=SearchType.TreeSearch(),
    max_depth=100,
    max_moves=10000,
    max_runtime=30,  # positive integer seconds, or None
    dot_filename="search.dot",  # optional string path
)
if found:
    solution = explorer.solution_state
    path = list(reversed(explorer.solution_path))  # initial to solution
```

The example assumes `initial_state` and `goal_state` have been defined by the
problem. By default, the strategy is `DepthFirst()` with `TreeSearch()`, and
`is_solution_path=True`. A stored path runs from solution to initial state;
with `is_solution_path=False` it is `None`. `False` means no solution was
returned: search may have exhausted the frontier or hit a limit. The engine
stops on the first state for which `is_terminate()` is true, so implement and
justify any optimality or exhaustive-search logic separately. DOT output is
optional and may overwrite the named file.
`explorer.num_decisions`, `explorer.num_failed_decisions`, and
`explorer.total_time` provide search statistics; the return value alone does
not identify which limit stopped a search. Limits are checked by the search
loop, not as hard preemption of user callbacks such as `get_moves()`.

## Validation and example algorithms

- Test the problem's moves, constraints, stopping condition, expected result,
  and relevant edge cases. Where applicable, cover equal priorities, invalid
  moves, unreachable goals, search limits, and shared-context isolation across
  independent searches. Check returned paths and objectives, not just `found`.
- When implementing Dijkstra as one possible application, require
  nonnegative edge weights and handle queued alternatives correctly. For A*,
  validate heuristic and duplicate-handling assumptions, including cheaper
  alternatives and reopening behavior where needed.
- In a checkout, see `examples/backtrack_tree_search/`,
  `examples/graph_search/`, `examples/a_star/`,
  `examples/djikstra_shortest_path/`, and `examples/branch_and_bound/`.
  Outside the checkout, browse the examples at
  https://github.com/skadio/explorateur/tree/master/examples. Examples are not
  assumed to be installed with the Python package.
