"""M2 - Backtracking Search for the Graph Colouring Problem.

Public API (matches the Interface Contract):

    solve_backtracking(g, timeout_s=10.0) -> Result

Helpers (used by the tests and the report):

    backtrack_k(g, k, deadline=None)  -> BacktrackOutcome
    is_safe(v, c, colouring, nbrs)    -> bool
    order_vertices(g)                 -> list[str]

How it works
------------
The solver is exact: it tries k = lower bound, lower bound + 1, ... and the
first k for which backtrack_k finds a valid colouring is the chromatic number.
Search is a recursive depth-first search over the vertices, with three things
that keep it small:

* Vertex ordering: highest degree first (ties broken by name, the same order
  the greedy upper bound uses).
* Pruning: a colour is only tried if no already-coloured neighbour has it.
* Symmetry breaking: the first vertex always gets colour 0 and any vertex may
  use at most ONE colour that has not been used before. Permuting the colour
  names never gives a new solution, so those branches are skipped.

Counters (Result.iterations / Result.backtracks):

* iterations = steps = every (vertex, colour) attempt, accepted or rejected.
* backtracks = number of times a vertex ran out of colours and the search
  returned to the previous vertex.
"""
from __future__ import annotations

import sys
import time
from typing import Dict, List, NamedTuple, Optional

from src.common import Colouring, Graph, Result
from src.graph_model import clique_lower_bound, greedy_upper_bound

MAX_LOG_LINES = 5000  # keeps the UI log readable on big graphs


class BacktrackOutcome(NamedTuple):
    """What backtrack_k returns for one fixed k."""

    colouring: Optional[Colouring]  # None if k colours are not enough (or timeout)
    steps: int
    backtracks: int
    timed_out: bool
    log: List[str]


class _Timeout(Exception):
    pass


def order_vertices(g: Graph) -> List[str]:
    """Highest degree first; ties broken by vertex name (deterministic)."""
    return sorted(g.vertices, key=lambda v: (-g.degree(v), v))


def is_safe(v: str, c: int, colouring: Colouring, nbrs: Dict[str, List[str]]) -> bool:
    """True if no already-coloured neighbour of v has colour c."""
    for u in nbrs[v]:
        if colouring.get(u) == c:
            return False
    return True


def backtrack_k(
    g: Graph,
    k: int,
    deadline: Optional[float] = None,
    use_ordering: bool = True,
    use_symmetry: bool = True,
) -> BacktrackOutcome:
    """Try to colour g with at most k colours (0..k-1).

    deadline is an absolute time.perf_counter() value (None = no limit).
    use_ordering / use_symmetry exist only so the report can compare the
    search with and without each improvement; solve_backtracking uses both.
    """
    vertices = g.vertices
    n = len(vertices)
    log: List[str] = []

    if n == 0:
        return BacktrackOutcome({}, 0, 0, False, log)
    if k <= 0:
        return BacktrackOutcome(None, 0, 0, False, log)

    order = order_vertices(g) if use_ordering else vertices
    nbrs = {v: g.neighbors(v) for v in vertices}
    colouring: Colouring = {}
    steps = 0
    backtracks = 0

    def note(msg: str) -> None:
        if len(log) < MAX_LOG_LINES:
            log.append(msg)
        elif len(log) == MAX_LOG_LINES:
            log.append("... log truncated ...")

    def place(i: int, max_used: int) -> bool:
        nonlocal steps, backtracks
        if i == n:
            return True
        v = order[i]
        # Symmetry breaking: colours 0..max_used are old, max_used+1 is the one new colour.
        limit = min(k, max_used + 2) if use_symmetry else k
        for c in range(limit):
            steps += 1
            if deadline is not None and time.perf_counter() >= deadline:
                raise _Timeout
            if is_safe(v, c, colouring, nbrs):
                colouring[v] = c
                note(f"assign {v}={c}")
                if place(i + 1, max(max_used, c)):
                    return True
                del colouring[v]
            else:
                note(f"reject {v}={c}")
        if i > 0:
            backtracks += 1
            note(f"backtrack {v}")
        return False

    old_limit = sys.getrecursionlimit()
    sys.setrecursionlimit(max(old_limit, n + 200))
    try:
        found = place(0, -1)
    except _Timeout:
        return BacktrackOutcome(None, steps, backtracks, True, log)
    finally:
        sys.setrecursionlimit(old_limit)

    return BacktrackOutcome(dict(colouring) if found else None, steps, backtracks, False, log)


def _greedy_colouring(g: Graph) -> Colouring:
    """Fallback used only on timeout: greedy colouring in degree order."""
    nbrs = {v: g.neighbors(v) for v in g.vertices}
    colouring: Colouring = {}
    for v in order_vertices(g):
        used = {colouring[u] for u in nbrs[v] if u in colouring}
        c = 0
        while c in used:
            c += 1
        colouring[v] = c
    return colouring


def solve_backtracking(g: Graph, timeout_s: float = 10.0) -> Result:
    """Exact solver: smallest k (from the lower bound up) that can be coloured.

    If the time limit is hit, returns Result(timed_out=True) holding the best
    colouring known (the greedy one, not proven optimal).
    """
    start = time.perf_counter()

    def elapsed_ms() -> float:
        return (time.perf_counter() - start) * 1000

    if len(g.vertices) == 0:
        return Result(
            algorithm="Backtracking",
            success=True,
            colouring={},
            k_used=0,
            conflicts=0,
            time_ms=elapsed_ms(),
            iterations=0,
            backtracks=0,
            log=["Empty graph: no colouring required."],
        )

    deadline = None if timeout_s is None else start + timeout_s
    lower = max(1, clique_lower_bound(g))
    upper = max(lower, greedy_upper_bound(g))

    log: List[str] = [f"Bounds: lower={lower}, upper={upper}."]
    total_steps = 0
    total_backtracks = 0

    def add(lines: List[str]) -> None:
        for line in lines:
            if len(log) < MAX_LOG_LINES:
                log.append(line)
            elif len(log) == MAX_LOG_LINES:
                log.append("... log truncated ...")

    for k in range(lower, upper + 1):
        add([f"Trying k={k}."])
        out = backtrack_k(g, k, deadline)
        total_steps += out.steps
        total_backtracks += out.backtracks
        add(out.log)

        if out.timed_out:
            fallback = _greedy_colouring(g)
            log.append(  # closing lines bypass the log cap on purpose
                f"Timeout ({timeout_s}s) while trying k={k}. Returning the greedy "
                "colouring, which is valid but NOT proven optimal."
            )
            return Result(
                algorithm="Backtracking",
                success=g.is_valid(fallback),
                colouring=fallback,
                k_used=len(set(fallback.values())),
                conflicts=g.count_conflicts(fallback),
                time_ms=elapsed_ms(),
                iterations=total_steps,
                backtracks=total_backtracks,
                log=log,
                timed_out=True,
            )

        if out.colouring is not None and g.is_valid(out.colouring):
            log.append(f"Valid colouring found with k={k}; k={k} is optimal (chi={k}).")
            return Result(
                algorithm="Backtracking",
                success=True,
                colouring=out.colouring,
                k_used=len(set(out.colouring.values())),
                conflicts=0,
                time_ms=elapsed_ms(),
                iterations=total_steps,
                backtracks=total_backtracks,
                log=log,
            )

        add([f"k={k} is impossible (search space exhausted)."])

    # Cannot happen (a colouring with `upper` colours always exists), kept so a
    # Result is always returned.
    log.append("No valid colouring found.")
    return Result(
        algorithm="Backtracking",
        success=False,
        colouring=None,
        k_used=None,
        conflicts=len(g.edges),
        time_ms=elapsed_ms(),
        iterations=total_steps,
        backtracks=total_backtracks,
        log=log,
    )
