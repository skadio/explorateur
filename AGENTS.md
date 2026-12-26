# Working on Explorateur

Explorateur is a Python state-space search library. Users implement `BaseState`
and `BaseMove`; `Explorateur.search()` supplies the search engine. Preserve its
public API and behavior unless the task explicitly changes them.

## Repository map

- `explorateur/explorateur.py`: search loop, limits, results, and DOT output.
- `explorateur/state/`: state/move contracts and frontier/visited storage.
- `explorateur/search/`: exploration/search types and transitions.
- `examples/`: backtracking, graph search, A*, Dijkstra (directory
  `djikstra_shortest_path`), and branch and bound.
- `tests/`: `unittest` cases, including focused algorithm and storage tests.
- `.github/skills/explorateur/SKILL.md`: reusable guidance for modeling and
  solving problems with this library.

The skill is project-scoped in this checkout, not installed by `pip install
explorateur`. To reuse it in another GitHub Copilot project, install or copy its
directory to that project's `.github/skills/explorateur/` or a supported personal
skills directory. Skill discovery varies by agent.

## Development and validation

- The package uses `pyproject.toml`/Flit and declares Python >= 3.8. The runtime
  dependency is OR-Tools. Install into an isolated environment when needed:
  `python -m pip install -e .`.
- From the repository root, run a focused test, for example
  `python -m unittest -q tests.test_a_star tests.test_dijkstra tests.test_storage`.
  Run the full suite with `python -m unittest discover -s tests`.
- The branch-and-bound tests use OR-Tools and MPS files under `examples/data/`;
  report dependency or solver failures explicitly instead of assuming they are
  search-engine regressions.
- Tests and examples can write DOT files, sometimes at fixed paths. Check the
  worktree afterward and do not include incidental generated changes.
- Keep examples, tests, and public documentation aligned with changes to
  search semantics or public interfaces. Prefer focused regression tests.

## Search-engine invariants

- The engine deep-copies states and attaches a pending transition before
  enqueueing them. For informed search it calls `get_objective()` on that
  pending state before `execute()` applies the move.
- `GraphSearch` stores states in a set. Equality and hashing must represent
  stable problem identity, not engine IDs or mutable transition metadata.
- `MinFirst`/`MaxFirst` heap entries compare states when objective values tie;
  preserve or deliberately document tie-breaking behavior.
- `search()` returns on the first terminating state; an ordering strategy alone
  does not guarantee an optimal solution. `False` can mean exhaustion or a
  limit, not necessarily infeasibility.
