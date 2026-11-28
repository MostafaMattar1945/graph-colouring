import pytest

import src.ma as ma_module

from src.common import GAParams
from src.graph_model import (
    EXPECTED_CHI,
    Graph,
    greedy_upper_bound,
    list_presets,
    load_preset,
    random_graph,
)
from src.ma import solve_ma


def create_k5_graph():
    return Graph.from_edges(
        list("ABCDE"),
        [
            ("A", "B"), ("A", "C"), ("A", "D"), ("A", "E"),
            ("B", "C"), ("B", "D"), ("B", "E"),
            ("C", "D"), ("C", "E"),
            ("D", "E")
        ]
    )


def create_bipartite_graph():
    return Graph.from_edges(
        list("ABCDEF"),
        [
            ("A", "D"), ("A", "E"), ("A", "F"),
            ("B", "D"), ("B", "E"), ("B", "F"),
            ("C", "D"), ("C", "E"), ("C", "F")
        ]
    )


@pytest.mark.parametrize("name", list_presets())
def test_ma_solves_every_preset_with_expected_chi(name):
    g = load_preset(name)
    params = GAParams(pop_size=30, generations=200, seed=42)

    result = solve_ma(g, params)

    assert result.algorithm == "MA"
    assert result.success is True
    assert result.conflicts == 0
    assert g.is_valid(result.colouring)
    assert result.k_used == EXPECTED_CHI[name]


def test_ma_solves_random_graph_validly():
    g = random_graph(30, 0.3, seed=2)
    params = GAParams(pop_size=30, generations=100, seed=1)

    result = solve_ma(g, params)

    assert result.success is True
    assert g.is_valid(result.colouring)
    assert result.k_used <= greedy_upper_bound(g)


def test_ma_reproducibility_with_same_seed():
    g = load_preset("petersen")
    params = GAParams(seed=42)

    result1 = solve_ma(g, params)
    result2 = solve_ma(g, params)

    assert result1.colouring == result2.colouring
    assert result1.k_used == result2.k_used
    assert result1.history == result2.history
    assert result1.iterations == result2.iterations


def test_ma_with_roulette_selection():
    g = create_bipartite_graph()
    params = GAParams(selection="roulette", seed=42)

    result = solve_ma(g, params)

    assert result.success is True
    assert g.is_valid(result.colouring)


def test_ma_with_no_local_search_still_works():
    # ls_rate = 0 means the MA behaves like a plain GA.
    g = create_bipartite_graph()
    params = GAParams(pop_size=50, generations=100, ls_rate=0.0, seed=42)

    result = solve_ma(g, params)

    assert result.success is True
    assert g.is_valid(result.colouring)


def test_ma_history_never_gets_worse_and_ends_at_zero():
    g = random_graph(30, 0.3, seed=2)
    params = GAParams(pop_size=30, generations=100, seed=1)

    result = solve_ma(g, params)

    assert len(result.history) >= 1
    assert result.history == sorted(result.history, reverse=True)
    assert result.history[-1] == 0


def test_ma_success_always_means_a_valid_colouring():
    # Solver honesty: success=True must never come with conflicts > 0.
    for name in list_presets():
        g = load_preset(name)
        result = solve_ma(g, GAParams(seed=3))

        if result.success:
            assert result.conflicts == 0
            assert g.is_valid(result.colouring)


def test_ma_failure_returns_none_colouring(monkeypatch):
    g = create_k5_graph()
    params = GAParams(pop_size=20, generations=30, seed=42)

    # Force the fixed-k solver to return an invalid colouring.
    def fake_solve_ma_fixed_k(g, k, params, rng=None):
        individual = [0] * len(g.vertices)
        conflicts = g.count_conflicts(dict(zip(g.vertices, individual)))

        return individual, [conflicts], 1

    monkeypatch.setattr(ma_module, "solve_ma_fixed_k", fake_solve_ma_fixed_k)

    result = solve_ma(g, params)

    assert result.success is False
    assert result.colouring is None
    assert result.conflicts > 0
    assert result.k_used == 5


def test_ma_empty_graph():
    result = solve_ma(Graph(), GAParams(seed=42))

    assert result.success is True
    assert result.algorithm == "MA"
    assert result.colouring == {}
    assert result.k_used == 0
    assert result.conflicts == 0
    assert result.iterations == 0


def test_ma_graph_without_edges_uses_one_colour():
    g = Graph.from_edges(["A", "B", "C"], [])

    result = solve_ma(g, GAParams(seed=42))

    assert result.success is True
    assert result.k_used == 1
    assert g.is_valid(result.colouring)


def test_ma_rejects_invalid_selection_name():
    g = load_preset("petersen")

    with pytest.raises(ValueError):
        solve_ma(g, GAParams(selection="bogus", seed=1))


def test_ma_rejects_invalid_pop_size_and_generations():
    g = load_preset("petersen")

    with pytest.raises(ValueError):
        solve_ma(g, GAParams(pop_size=0))

    with pytest.raises(ValueError):
        solve_ma(g, GAParams(generations=0))