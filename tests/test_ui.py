"""
tests/test_ui.py - Unit tests for M5 UI components and integration with M1, M2, M3, M4.
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pytest
from app import (
    decode_upload,
    describe_result,
    execute_solver,
    optimality_label,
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


# ---------------------------------------------------------------------------
# Result messages / table labels (pure functions)
# ---------------------------------------------------------------------------
def _result(**overrides):
    base = dict(
        algorithm="Backtracking", success=True, colouring={"A": 0, "B": 1},
        k_used=2, conflicts=0, time_ms=1.5, iterations=10,
    )
    base.update(overrides)
    return Result(**base)


def test_describe_result_success():
    level, msg = describe_result(_result())
    assert level == "success"
    assert "Valid colouring found (Backtracking)" in msg and "k = 2" in msg


def test_describe_result_timeout_is_a_warning_even_with_a_valid_colouring():
    # Backtracking returns a valid greedy colouring (success=True) on timeout.
    level, msg = describe_result(_result(timed_out=True, k_used=15), timeout_s=2.0)
    assert level == "warning"
    assert "timed out after 2s" in msg
    assert "NOT proven optimal" in msg


def test_describe_result_heuristic_failure_without_colouring_is_a_warning():
    failed = _result(algorithm="GA", success=False, colouring=None, k_used=5, conflicts=3)
    level, msg = describe_result(failed)
    assert level == "warning"
    assert "GA did not find a valid colouring" in msg and "3 conflicting edge(s)" in msg


def test_describe_result_invalid_colouring_is_an_error():
    bad = _result(success=False, colouring={"A": 0, "B": 0}, conflicts=1)
    level, msg = describe_result(bad)
    assert level == "error" and "1 conflicting edge(s)" in msg


def test_optimality_label_backtracking():
    assert optimality_label(_result(k_used=3)) == "Proved optimal (χ = 3)"
    assert optimality_label(_result(timed_out=True, k_used=3), known_chi=3) == "Not proven (timeout)"


def test_optimality_label_heuristics_use_known_or_proven_chi():
    ga = _result(algorithm="GA", k_used=5)
    assert optimality_label(ga, known_chi=5) == "Optimal (k = χ = 5)"
    assert optimality_label(ga, known_chi=4) == "Sub-optimal (k = 5, χ = 4)"
    assert optimality_label(ga, proven_chi=5) == "Optimal (k = χ = 5)"
    assert optimality_label(ga) == "k = 5 (χ unknown)"
    failed = _result(algorithm="MA", success=False, colouring=None, k_used=4)
    assert optimality_label(failed, known_chi=3) == "No valid colouring"


def test_decode_upload_handles_bom_and_non_utf8_without_crashing():
    from src.graph_model import parse_csv

    bom_csv = "\ufeffu,v\nA,B\nB,C\n".encode("utf-8")
    g = parse_csv(decode_upload(bom_csv))
    assert set(g.vertices) == {"A", "B", "C"}  # header skipped, BOM removed

    assert "é" in decode_upload("é".encode("latin-1"))  # not valid UTF-8: no exception


# ---------------------------------------------------------------------------
# Headless Streamlit run (what the user actually sees)
# ---------------------------------------------------------------------------
def _app_test():
    pytest.importorskip("streamlit.testing.v1")
    from streamlit.testing.v1 import AppTest

    return AppTest.from_file(str(Path(__file__).resolve().parent.parent / "app.py"), default_timeout=120)


def test_app_warns_when_ga_fails_instead_of_showing_a_blank_tab():
    at = _app_test().run()
    at.radio[0].set_value("Random Generator G(n, p)").run()
    at.slider[0].set_value(30)
    at.slider[1].set_value(0.5)
    at.run()
    at.radio[1].set_value("Genetic Algorithm (GA)").run()
    for sl in at.slider:
        if sl.label.startswith("Generations"):
            sl.set_value(20)
        elif sl.label.startswith("Population"):
            sl.set_value(10)
        elif sl.label.startswith("Patience"):
            sl.set_value(10)
    at.run()
    at.button[0].click().run()

    assert not at.exception
    assert at.session_state["results"]["GA"].success is False  # tiny budget: GA cannot solve it
    assert any("did not find a valid colouring" in w.value for w in at.warning)


def test_app_shows_timeout_warning_not_green_success():
    at = _app_test()
    exam = load_preset("exam_schedule")
    at.session_state["graph_key"] = (tuple(sorted(exam.vertices)), tuple(sorted(exam.edges)))
    at.session_state["results"] = {
        "Backtracking": _result(colouring={v: i for i, v in enumerate(exam.vertices)},
                                k_used=7, timed_out=True)
    }
    at.run()

    assert not at.exception
    assert any("timed out" in w.value for w in at.warning)
    assert not any("Valid colouring found" in s.value for s in at.success)


def test_app_rejects_self_loop_with_clear_message():
    at = _app_test().run()
    at.radio[0].set_value("Manual Text").run()
    at.text_area[0].set_value("A B\nC-C").run()
    assert not at.exception
    assert any("Self-loops" in e.value for e in at.error)

