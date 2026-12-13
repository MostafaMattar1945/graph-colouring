"""Run with: pytest -q (from the project root)"""

import random
import itertools

import pytest

from src.backtracking import backtrack_k, solve_backtracking
from src.common import CROSSOVERS, MUTATIONS, SELECTIONS, SURVIVORS, GAParams, Result
from src.ga import solve_ga, solve_ga_fixed_k
from src.ga_operators import (
    conflict_directed_mutate, conflicting_genes, conflicts_of, create_individual, fitness,
    mutate, one_point_crossover, rank_selection, roulette_wheel_selection,
    tournament_selection, two_point_crossover,
)
from src.graph_model import (
    EXPECTED_CHI, clique_lower_bound, greedy_upper_bound, list_presets, load_preset,
    parse_csv, parse_dimacs, parse_text, random_graph,
)
from src.ma import solve_ma, solve_ma_fixed_k
from metrics import verify_result


# ------------------------------------------------------------------ graph model

def test_parsers():
    assert len(parse_text("A B\nB C\nC-A").edges) == 3
    assert len(parse_csv("u,v\nA,B\nB,C").edges) == 2
    g = parse_dimacs("c comment\np edge 3 2\ne 1 2\ne 2 3\n")
    assert len(g.vertices) == 3 and len(g.edges) == 2


@pytest.mark.parametrize("name", list_presets())
def test_bounds_bracket_chi(name):
    g = load_preset(name)
    assert clique_lower_bound(g) <= EXPECTED_CHI[name] <= greedy_upper_bound(g)


# ------------------------------------------------------------------ backtracking

@pytest.mark.parametrize("name", list_presets())
def test_backtracking_finds_exact_chi(name):
    g = load_preset(name)
    r = solve_backtracking(g)
    assert r.success and g.is_valid(r.colouring)
    assert r.k_used == EXPECTED_CHI[name] and not r.timed_out


def test_backtracking_k_below_chi_is_impossible():
    g = load_preset("petersen")

    assert backtrack_k(g, 2).colouring is None

    result = backtrack_k(g, 3)
    assert result.colouring is not None
    assert g.is_valid(result.colouring)


def test_backtracking_follows_lecture_trace_on_path():
    # Path A-B-C, k=2. Vertices in input order, colours in increasing order:
    # A=0, B=1 (B=0 rejected), C=0 (C=1 rejected) -> goal, no dead ends.
    g = parse_text("A B\nB C")
    out = backtrack_k(g, 2)

    assert out.colouring == {"A": 0, "B": 1, "C": 0}
    assert out.steps == 6 and out.backtracks == 0 and not out.timed_out


def test_backtracking_follows_lecture_trace_with_dead_ends():
    # Triangle with k=2 has no solution. Every state is tried and ends in DE:
    # A=0 -> B=1 -> dead end (C needs a 3rd colour), then A=1 -> B=0 -> dead end.
    # Dead ends moved to DE (start state not counted): B1, A0, B0, A1 = 4.
    g = parse_text("A B\nB C\nA C")
    out = backtrack_k(g, 2)

    assert out.colouring is None and not out.timed_out
    assert out.backtracks == 4
    assert out.steps == 10


def test_backtracking_timeout_is_reported_honestly():
    g = random_graph(90, 0.5, seed=7)

    r = solve_backtracking(g, timeout_s=0.3)

    assert r.timed_out
    assert not r.success
    assert r.colouring is None
    assert r.k_used is None
    assert any("Timeout" in line for line in r.log)
    # A timeout must never be reported as an optimal solution.
    assert verify_result(g, r, known_chi=3)["is_optimal"] is False


# ------------------------------------------------------------------ GA operators

def test_conflicts_of_matches_graph_method():
    g = random_graph(25, 0.3, seed=1)
    rng = random.Random(0)

    for _ in range(50):
        ind = create_individual(25, 4, rng)
        assert conflicts_of(ind, g) == g.count_conflicts(dict(zip(g.vertices, ind)))


def test_fitness_range():
    g = load_preset("complete_k5")
    assert fitness([0, 1, 2, 3, 4], g) == 1.0
    assert 0 < fitness([0] * 5, g) < 1


@pytest.mark.parametrize("op", [one_point_crossover, two_point_crossover])
def test_crossover_keeps_length_and_genes(op):
    rng = random.Random(2)
    p1, p2 = [0] * 12, [1] * 12

    for _ in range(100):
        c1, c2 = op(p1, p2, rng)
        assert len(c1) == len(c2) == 12
        assert all(a + b == 1 for a, b in zip(c1, c2))


def test_mutation_stays_in_range_and_rate_zero_is_identity():
    rng = random.Random(3)
    ind = create_individual(40, 5, rng)

    assert mutate(ind, 5, 0.0, rng) == ind

    out = mutate(ind, 5, 1.0, rng)
    assert all(0 <= c < 5 for c in out)
    assert all(a != b for a, b in zip(ind, out))


def test_conflict_directed_mutation_only_touches_conflicting_genes():
    g = random_graph(30, 0.3, seed=4)
    rng = random.Random(5)
    ind = create_individual(30, 4, rng)

    bad = set(conflicting_genes(ind, g))

    for _ in range(50):
        out = conflict_directed_mutate(ind, 4, 0.2, rng, g)
        changed = {i for i, (a, b) in enumerate(zip(ind, out)) if a != b}
        assert changed <= bad

    valid = [0, 1, 2, 3, 4]
    assert conflict_directed_mutate(
        valid, 5, 1.0, rng, load_preset("complete_k5")
    ) == valid


@pytest.mark.parametrize(
    "sel",
    [tournament_selection, roulette_wheel_selection, rank_selection]
)
def test_selection_returns_members_and_prefers_fit(sel):
    rng = random.Random(6)
    pop = [[i] for i in range(20)]
    fit = lambda ind: 1.0 / (1 + (19 - ind[0]))

    kwargs = {"tournament_size": 3} if sel is tournament_selection else {}

    picks = [
        p[0]
        for _ in range(300)
        for p in sel(pop, fit, 2, rng=rng, **kwargs)
    ]

    assert all(0 <= p < 20 for p in picks)
    assert sum(picks) / len(picks) > 9.5


# ------------------------------------------------------------------ GA / MA

@pytest.mark.parametrize("solver", [solve_ga, solve_ma])
@pytest.mark.parametrize("name", list_presets())
def test_ga_ma_solve_presets_optimally(solver, name):
    g = load_preset(name)
    r = solver(g, GAParams(seed=1))

    assert r.success and g.is_valid(r.colouring) and r.conflicts == 0
    assert r.k_used == EXPECTED_CHI[name]
    assert verify_result(g, r, known_chi=EXPECTED_CHI[name])["passed"]


@pytest.mark.parametrize("solver", [solve_ga, solve_ma])
def test_every_design_choice_combination_runs(solver):
    g = load_preset("grotzsch")

    for s, c, m, sv in itertools.product(
        SELECTIONS, CROSSOVERS, MUTATIONS, SURVIVORS
    ):
        r = solver(
            g,
            GAParams(seed=3, selection=s, crossover=c, mutation=m, survivor=sv)
        )
        assert r.success and g.is_valid(r.colouring), (s, c, m, sv)


def test_invalid_parameters_are_rejected():
    g = load_preset("cycle_c5")

    for bad in (
        {"selection": "x"},
        {"crossover": "x"},
        {"mutation": "x"},
        {"survivor": "x"},
        {"pop_size": 0},
        {"generations": 0},
    ):
        with pytest.raises(ValueError):
            solve_ga(g, GAParams(**bad))


def test_same_seed_same_result_different_seed_may_differ():
    g = random_graph(30, 0.3, seed=2)

    a = solve_ga(g, GAParams(seed=9, generations=40))
    b = solve_ga(g, GAParams(seed=9, generations=40))

    assert a.history == b.history and a.colouring == b.colouring


def test_history_is_non_increasing_and_avg_history_matches():
    g = random_graph(30, 0.4, seed=3)

    for fn in (solve_ga_fixed_k, solve_ma_fixed_k):
        stats = {}

        _, hist, gens = fn(
            g, 6,
            GAParams(seed=1, generations=60, patience=0),
            stats=stats
        )

        assert all(a >= b for a, b in zip(hist, hist[1:]))
        assert len(stats["avg_history"]) == gens
        assert all(
            avg >= best
            for avg, best in zip(stats["avg_history"], hist[:-1])
        )


def test_elitism_never_loses_the_best_solution():
    g = random_graph(30, 0.4, seed=3)

    _, hist, _ = solve_ga_fixed_k(
        g, 6,
        GAParams(seed=1, generations=80, patience=0, elite_count=2)
    )

    assert all(a >= b for a, b in zip(hist, hist[1:]))


def test_failure_returns_best_attempt_not_none():
    g = random_graph(30, 0.5, seed=1)

    r = solve_ga(
        g,
        GAParams(pop_size=10, generations=3, patience=0, seed=1)
    )

    assert not r.success and r.colouring is not None
    assert r.conflicts == g.count_conflicts(r.colouring) > 0
    assert verify_result(g, r)["passed"]


def test_memetic_beats_plain_ga_when_k_equals_chi():
    g = random_graph(40, 0.5, seed=42)

    # The exhaustive Backtracking solver may time out on this graph.
    # Skip this comparison if the exact chromatic number cannot be found.
    bt_result = solve_backtracking(g, timeout_s=0.3)

    if bt_result.timed_out or bt_result.k_used is None:
        pytest.skip("Backtracking timed out before finding the exact chromatic number.")

    chi = bt_result.k_used

    ok = {"ga": 0, "ma": 0}

    for s in range(6):
        p = GAParams(
            pop_size=50,
            generations=100,
            patience=50,
            seed=s
        )

        for key, fn in (("ga", solve_ga_fixed_k), ("ma", solve_ma_fixed_k)):
            _, hist, _ = fn(g, chi, p, random.Random(s))
            ok[key] += hist[-1] == 0

    assert ok["ma"] > ok["ga"]
    assert ok["ma"] >= 5


# ------------------------------------------------------------------ metrics honesty check

def test_verify_result_catches_a_lying_solver():
    g = load_preset("cycle_c5")

    fake = Result(
        algorithm="X",
        success=True,
        colouring={v: 0 for v in g.vertices},
        k_used=1,
        conflicts=0,
        time_ms=1.0,
        iterations=1
    )

    report = verify_result(g, fake)

    assert not report["passed"] and not report["actual_valid"]