"""M2 - Backtracking Search for the Graph Colouring Problem."""

from __future__ import annotations

import time
from collections import deque
from typing import Deque, Dict, List, NamedTuple, Optional

from src.common import Colouring, Graph, Result

MAX_LOG_LINES = 5000  # keeps the UI log readable on big graphs


class BacktrackOutcome(NamedTuple):
    """What backtrack_k returns for one fixed k."""

    colouring: Optional[Colouring]  # None if k colours are not enough (or timeout)
    steps: int
    backtracks: int
    timed_out: bool
    log: List[str]


class State:
    """One node of the search tree = a partial colouring.

    depth  = how many vertices are already coloured (vertices[0..depth-1]).
    colour = the colour given to the LAST coloured vertex (None for the start).
    """

    __slots__ = ("depth", "colour")

    def __init__(self, depth: int, colour: Optional[int]) -> None:
        self.depth = depth
        self.colour = colour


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
) -> BacktrackOutcome:
    """Try to colour g with at most k colours (0..k-1), as in the lecture.

    Lists (the head of each list is the LEFT end of the deque):
      SL  = state list: the path from the start state to the current state
      NSL = new state list: states waiting to be evaluated
      DE  = dead ends: states whose descendants contain no goal
      CS  = current state

    State space: a state is a partial colouring of vertices[0..depth-1].
    Action: give vertices[depth] one of the colours 0..k-1 that no already
    coloured neighbour uses. Goal: all vertices are coloured.

    deadline is an absolute time.perf_counter() value (None = no limit).
    """
    vertices = g.vertices
    n = len(vertices)
    log: List[str] = []

    if n == 0:
        return BacktrackOutcome({}, 0, 0, False, log)
    if k <= 0:
        return BacktrackOutcome(None, 0, 0, False, log)

    nbrs = {v: g.neighbors(v) for v in vertices}
    colouring: Colouring = {}  # always equals the assignments stored in SL
    steps = 0  # colour attempts
    backtracks = 0  # states moved to DE (not counting the start state)

    def note(msg: str) -> None:
        if len(log) < MAX_LOG_LINES:
            log.append(msg)
        elif len(log) == MAX_LOG_LINES:
            log.append("... log truncated ...")

    def add_to_sl(state: State) -> None:
        SL.appendleft(state)
        if state.depth > 0:
            colouring[vertices[state.depth - 1]] = state.colour

    def remove_first_of_sl() -> None:
        state = SL.popleft()
        if state.depth > 0:
            del colouring[vertices[state.depth - 1]]

    start = State(0, None)
    SL: Deque[State] = deque()
    NSL: Deque[State] = deque([start])
    DE: List[State] = []
    CS = start
    add_to_sl(CS)

    while NSL:
        if CS.depth == n:  # CS meets the goal description
            return BacktrackOutcome(dict(colouring), steps, backtracks, False, log)

        # Generate the children of CS (legal colours for the next vertex).
        v = vertices[CS.depth]
        children: List[State] = []
        for c in range(k):
            steps += 1
            if deadline is not None and time.perf_counter() >= deadline:
                return BacktrackOutcome(None, steps, backtracks, True, log)
            if is_safe(v, c, colouring, nbrs):
                children.append(State(CS.depth + 1, c))
                note(f"assign {v}={c}")
            else:
                note(f"reject {v}={c}")

        if not children:
            # Dead end: move CS (and every parent whose children are all
            # dead) to DE, then continue with the next state on NSL.
            while SL and CS is SL[0]:
                DE.append(CS)
                if CS.depth > 0:
                    backtracks += 1
                    note(f"backtrack {vertices[CS.depth - 1]}")
                remove_first_of_sl()
                NSL.popleft()
                if not NSL:
                    return BacktrackOutcome(None, steps, backtracks, False, log)
                CS = NSL[0]
            add_to_sl(CS)
        else:
            # Place the children on the front of NSL (first colour first).
            for child in reversed(children):
                NSL.appendleft(child)
            CS = NSL[0]
            add_to_sl(CS)

    return BacktrackOutcome(None, steps, backtracks, False, log)


def solve_backtracking(g: Graph, timeout_s: float = 10.0) -> Result:
    """Exact solver: tries k from 1 to the number of vertices.

    If the time limit is hit, returns a timeout result without
    using a greedy fallback.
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

    lower = 1
    upper = len(g.vertices)

    log: List[str] = [
        f"Trying number of colours from {lower} to {upper}."
    ]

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
            log.append(
                f"Timeout ({timeout_s}s) while trying k={k}. "
                "No colouring returned because the search was not completed."
            )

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
                timed_out=True,
            )

        if out.colouring is not None and g.is_valid(out.colouring):
            log.append(
                f"Valid colouring found with k={k}; "
                f"k={k} is optimal (chi={k})."
            )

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

    # A valid colouring with n different colours always exists.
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