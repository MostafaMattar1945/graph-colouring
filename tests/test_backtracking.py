import itertools
import time

import pytest

from src.backtracking import (
    backtrack_k,
    is_safe,
    order_vertices,
    solve_backtracking,
)
from src.common import Graph, Result
from src.graph_model import (
    EXPECTED_CHI,
    list_presets,
    load_preset,
    random_graph,
)


# ---------- helpers ----------

def brute_force_chi(g):
    """Independent check: smallest k with a proper colouring, by brute force."""
    vs = g.vertices
    for k in range(1, len(vs) + 1):
        for combo in itertools.product(range(k), repeat=len(vs)):
            if g.is_valid(dict(zip(vs, combo))):
                return k
    return 0


# ---------- is_safe ----------

def test_is_safe_detects_same_colour_neighbour():
    g = Graph.from_edges(["A", "B", "C"], [("A", "B"), ("B", "C")])
    nbrs = {v: g.neighbors(v) for v in g.vertices}
    assert not is_safe("B", 0, {"A": 0}, nbrs)
    assert is_safe("B", 1, {"A": 0}, nbrs)
    assert is_safe("C", 0, {"A": 0}, nbrs)  # A is not C's neighbour


def test_is_safe_isolated_vertex_always_safe():
    g = Graph.from_edges(["A"], [])
    assert is_safe("A", 0, {}, {"A": []})


# ---------- ordering ----------

def test_order_vertices_highest_degree_first():
    g = Graph.from_edges(["A", "B", "C", "D"], [("B", "A"), ("B", "C"), ("B", "D"), ("A", "C")])
    order = order_vertices(g)
    assert order[0] == "B"
    assert sorted(order) == sorted(g.vertices)


# ---------- backtrack_k ----------

def test_backtrack_k_returns_valid_colouring_on_c4():
    g = Graph.from_edges(["A", "B", "C", "D"], [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")])
    out = backtrack_k(g, 2)
    assert out.colouring is not None
    assert g.is_valid(out.colouring)
    assert set(out.colouring.values()) <= {0, 1}
    assert out.steps > 0


def test_backtrack_k_fails_properly_when_k_too_small():
    g = load_preset("complete_k5")
    out = backtrack_k(g, 4)
    assert out.colouring is None
    assert not out.timed_out
    assert out.backtracks > 0
    assert out.steps > 0


def test_backtrack_k_c5_needs_three():
    g = load_preset("cycle_c5")
    assert backtrack_k(g, 2).colouring is None
    out = backtrack_k(g, 3)
    assert out.colouring is not None and g.is_valid(out.colouring)


def test_backtrack_k_zero_colours():
    g = Graph.from_edges(["A"], [])
    assert backtrack_k(g, 0).colouring is None


def test_colours_are_integers_from_zero():
    g = load_preset("petersen")
    out = backtrack_k(g, 3)
    assert all(isinstance(c, int) and 0 <= c < 3 for c in out.colouring.values())


# ---------- solve_backtracking: presets / chromatic number ----------

@pytest.mark.parametrize("name", list_presets())
def test_presets_chromatic_number(name):
    g = load_preset(name)
    r = solve_backtracking(g)
    assert r.success is True
    assert r.timed_out is False
    assert r.conflicts == 0
    assert g.is_valid(r.colouring)
    assert r.k_used == EXPECTED_CHI[name]


def test_k_used_matches_number_of_colours_in_colouring():
    g = load_preset("grotzsch")
    r = solve_backtracking(g)
    assert r.k_used == len(set(r.colouring.values()))
    assert set(r.colouring) == set(g.vertices)


# ---------- special cases ----------

def test_empty_graph():
    g = Graph()
    r = solve_backtracking(g)
    assert r.success and r.colouring == {} and r.k_used == 0 and r.conflicts == 0
    assert r.iterations == 0 and r.backtracks == 0


def test_single_vertex():
    g = Graph.from_edges(["A"], [])
    r = solve_backtracking(g)
    assert r.success and r.colouring == {"A": 0} and r.k_used == 1


def test_graph_without_edges_needs_one_colour():
    g = Graph.from_edges(["A", "B", "C", "D"], [])
    r = solve_backtracking(g)
    assert r.success and r.k_used == 1
    assert set(r.colouring.values()) == {0}


def test_single_edge():
    g = Graph.from_edges(["A", "B"], [("A", "B")])
    r = solve_backtracking(g)
    assert r.success and r.k_used == 2 and g.is_valid(r.colouring)


def test_disconnected_graph():
    g = Graph.from_edges(
        ["A", "B", "C", "D", "E", "F", "X"],
        [("A", "B"), ("B", "C"), ("C", "A"), ("D", "E"), ("E", "F")],
    )
    r = solve_backtracking(g)
    assert r.success and r.k_used == 3 and g.is_valid(r.colouring)


def test_complete_graph_k6():
    vs = [str(i) for i in range(6)]
    g = Graph.from_edges(vs, [(a, b) for a, b in itertools.combinations(vs, 2)])
    r = solve_backtracking(g)
    assert r.success and r.k_used == 6


# ---------- correctness against an independent brute force ----------

@pytest.mark.parametrize("seed", range(12))
def test_matches_brute_force_on_small_random_graphs(seed):
    g = random_graph(6, 0.5, seed=seed)
    r = solve_backtracking(g)
    assert r.success and g.is_valid(r.colouring)
    assert r.k_used == brute_force_chi(g)


# ---------- Result contract ----------

def test_result_fields_follow_contract():
    g = load_preset("exam_schedule")
    r = solve_backtracking(g, timeout_s=10.0)
    assert isinstance(r, Result)
    assert r.algorithm == "Backtracking"
    assert isinstance(r.time_ms, float) and r.time_ms >= 0
    assert isinstance(r.iterations, int) and r.iterations > 0
    assert isinstance(r.backtracks, int) and r.backtracks >= 0
    assert r.conflicts == g.count_conflicts(r.colouring)
    assert isinstance(r.history, list)
    assert isinstance(r.log, list) and all(isinstance(x, str) for x in r.log)
    assert r.timed_out is False


def test_deterministic():
    g = load_preset("petersen")
    a, b = solve_backtracking(g), solve_backtracking(g)
    assert a.colouring == b.colouring
    assert (a.iterations, a.backtracks) == (b.iterations, b.backtracks)


def test_does_not_modify_the_graph():
    g = load_preset("grotzsch")
    edges, verts = g.edges, g.vertices
    solve_backtracking(g)
    assert g.edges == edges and g.vertices == verts


# ---------- counters and log ----------

def test_log_has_readable_assign_reject_backtrack_lines():
    g = load_preset("petersen")
    r = solve_backtracking(g)
    text = "\n".join(r.log)
    assert "assign " in text
    assert "reject " in text
    assert "backtrack " in text
    # format: "assign C=0"
    assert any(line.startswith("assign ") and "=" in line for line in r.log)


def test_steps_equal_assign_plus_reject_lines():
    g = load_preset("cycle_c5")
    r = solve_backtracking(g)
    n_lines = sum(1 for x in r.log if x.startswith(("assign ", "reject ")))
    assert r.iterations == n_lines


def test_backtracks_equal_backtrack_lines():
    g = load_preset("petersen")
    r = solve_backtracking(g)
    assert r.backtracks == sum(1 for x in r.log if x.startswith("backtrack "))


def test_log_is_capped_on_big_graphs():
    g = random_graph(40, 0.3, seed=1)
    r = solve_backtracking(g, timeout_s=5.0)
    assert len(r.log) <= 2 * 5000 + 10


# ---------- symmetry breaking and ordering ----------

def test_symmetry_breaking_first_vertex_zero_and_new_colours_in_order():
    g = load_preset("petersen")
    r = solve_backtracking(g)
    order = order_vertices(g)
    assert r.colouring[order[0]] == 0
    seen_max = -1
    for v in order:
        c = r.colouring[v]
        assert c <= seen_max + 1
        seen_max = max(seen_max, c)


@pytest.mark.parametrize("name", ["petersen", "grotzsch", "complete_k5"])
def test_improvements_never_increase_steps_on_infeasible_k(name):
    g = load_preset(name)
    k = EXPECTED_CHI[name] - 1
    plain = backtrack_k(g, k, use_ordering=False, use_symmetry=False)
    best = backtrack_k(g, k)
    assert plain.colouring is None and best.colouring is None
    assert best.steps <= plain.steps


def test_symmetry_breaking_strictly_reduces_steps_on_k5_k4():
    g = load_preset("complete_k5")
    plain = backtrack_k(g, 4, use_symmetry=False)
    sym = backtrack_k(g, 4)
    assert sym.steps < plain.steps


# ---------- timeout ----------

def test_timeout_returns_result_with_flag_and_valid_fallback():
    g = random_graph(70, 0.5, seed=3)
    t0 = time.perf_counter()
    r = solve_backtracking(g, timeout_s=0.2)
    wall = time.perf_counter() - t0
    assert isinstance(r, Result)
    assert r.timed_out is True
    assert wall < 3.0
    assert r.success and r.conflicts == 0 and g.is_valid(r.colouring)
    assert any("Timeout" in line for line in r.log)


def test_zero_timeout_still_returns_result():
    g = load_preset("petersen")
    r = solve_backtracking(g, timeout_s=0)
    assert isinstance(r, Result) and r.timed_out is True
    assert g.is_valid(r.colouring)


def test_no_timeout_flag_when_fast():
    g = load_preset("bipartite_k33")
    assert solve_backtracking(g, timeout_s=10.0).timed_out is False


def test_backtrack_k_deadline_in_the_past():
    g = load_preset("petersen")
    out = backtrack_k(g, 3, deadline=time.perf_counter() - 1)
    assert out.timed_out is True and out.colouring is None
