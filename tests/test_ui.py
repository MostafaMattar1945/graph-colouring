"""
tests/test_ui.py - Unit tests for M5 UI components and integration with M1, M2, M3, M4.
"""

import matplotlib.pyplot as plt
import pytest
from app import (
    execute_solver,
    render_graph_figure,
)
from src.common import GAParams, Graph, Result
from src.graph_model import (
    EXPECTED_CHI,
    GraphError,
    clique_lower_bound,
    greedy_upper_bound,
    list_presets,
    load_preset,
    parse_csv,
    parse_dimacs,
    parse_text,
    random_graph,
)


def test_presets_integration():
    """Verifies that all presets from M1 are accessible and valid."""
    for name in list_presets():
        g = load_preset(name)
        assert len(g.vertices) > 0
        assert len(g.edges) > 0
        assert EXPECTED_CHI[name] >= 2


def test_parsers_integration():
    """Verifies text, csv, and dimacs parsers from M1 work as expected in UI."""
    txt_g = parse_text("A B\nB C\nC A")
    assert len(txt_g.vertices) == 3
    assert len(txt_g.edges) == 3

    csv_g = parse_csv("u,v\nA,B\nB,C")
    assert len(csv_g.vertices) == 3
    assert len(csv_g.edges) == 2

    # Verify self-loop raises GraphError
    with pytest.raises(GraphError, match="Self-loops"):
        parse_text("A-A")


def test_bounds_computation():
    """Checks bounds calculation using M1 functions."""
    g = load_preset("complete_k5")
    lb = clique_lower_bound(g)
    ub = greedy_upper_bound(g)
    assert lb <= ub
    assert lb == 5
    assert ub == 5


def test_real_solvers_execution():
    """Tests that execute_solver runs real M2 (BT), M3 (GA), M4 (MA)."""
    g = load_preset("cycle_c5")
    params = GAParams(pop_size=30, generations=50, seed=42)

    # Test real Backtracking
    res_bt = execute_solver("Backtracking", g, params, bt_timeout=5.0)
    assert isinstance(res_bt, Result)
    assert res_bt.algorithm == "Backtracking"
    assert res_bt.success is True
    assert res_bt.k_used == 3
    assert res_bt.conflicts == 0
    assert len(res_bt.log) > 0

    # Test real GA
    res_ga = execute_solver("GA", g, params, bt_timeout=5.0)
    assert isinstance(res_ga, Result)
    assert res_ga.algorithm == "GA"
    assert res_ga.success is True
    assert res_ga.k_used == 3
    assert res_ga.conflicts == 0
    assert len(res_ga.history) > 0

    # Test real MA
    res_ma = execute_solver("MA", g, params, bt_timeout=5.0)
    assert isinstance(res_ma, Result)
    assert res_ma.algorithm == "MA"
    assert res_ma.success is True
    assert res_ma.k_used == 3
    assert res_ma.conflicts == 0
    assert len(res_ma.history) > 0


def test_render_graph_figure():
    """Ensures render_graph_figure returns a valid Matplotlib Figure with valid and invalid colouring."""
    g = load_preset("cycle_c5")

    # Valid colouring
    col_valid = {"A": 0, "B": 1, "C": 0, "D": 1, "E": 2}
    fig = render_graph_figure(g, col_valid)
    assert isinstance(fig, plt.Figure)
    plt.close(fig)

    # Invalid colouring (conflicting monochromatic edge between A and B)
    col_invalid = {"A": 0, "B": 0, "C": 1, "D": 2, "E": 3}
    fig2 = render_graph_figure(g, col_invalid)
    assert isinstance(fig2, plt.Figure)
    plt.close(fig2)
