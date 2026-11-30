import pandas as pd

from metrics import (
    aggregate_convergence_histories,
    build_comparison_dataframe,
    build_summary_dataframe,
    run_with_metrics,
    verify_result,
)
from src.backtracking import solve_backtracking
from src.common import GAParams, Graph, Result
from src.ga import solve_ga
from src.graph_model import load_preset
from src.ma import solve_ma


def _triangle() -> Graph:
    return Graph.from_edges(["A", "B", "C"], [("A", "B"), ("B", "C"), ("A", "C")])


def test_verify_result_catches_dishonest_conflicts():
    g = _triangle()
    dishonest = Result(
        algorithm="FakeGA",
        success=True,
        colouring={"A": 0, "B": 0, "C": 1},  # A-B conflict!
        k_used=2,
        conflicts=0,
        time_ms=1.0,
        iterations=5,
    )
    ver = verify_result(g, dishonest, known_chi=3)
    assert ver["passed"] is False
    assert ver["actual_conflicts"] == 1
    assert ver["actual_valid"] is False
    assert any("conflicts" in err.lower() for err in ver["errors"])


def test_verify_result_catches_subchromatic_and_missing_vertices():
    g = _triangle()

    # Sub-chromatic impossible claim
    sub_chi = Result(
        algorithm="Fake",
        success=True,
        colouring={"A": 0, "B": 1, "C": 0},
        k_used=2,
        conflicts=1,
        time_ms=1.0,
        iterations=1,
    )
    ver_sub = verify_result(g, sub_chi, known_chi=3)
    assert ver_sub["passed"] is False
    assert ver_sub["chi_consistent"] is False

    # Missing vertex in colouring
    missing = Result(
        algorithm="Fake",
        success=True,
        colouring={"A": 0, "B": 1},
        k_used=2,
        conflicts=0,
        time_ms=1.0,
        iterations=1,
    )
    ver_missing = verify_result(g, missing)
    assert ver_missing["passed"] is False
    assert ver_missing["all_vertices_coloured"] is False

    # success=True with colouring=None
    none_col = Result(
        algorithm="Fake",
        success=True,
        colouring=None,
        k_used=3,
        conflicts=0,
        time_ms=1.0,
        iterations=1,
    )
    ver_none = verify_result(g, none_col)
    assert ver_none["passed"] is False

    # k_used smaller than actual distinct colours used
    bad_k = Result(
        algorithm="Fake",
        success=True,
        colouring={"A": 0, "B": 1, "C": 2},
        k_used=2,
        conflicts=0,
        time_ms=1.0,
        iterations=1,
    )
    ver_k = verify_result(g, bad_k)
    assert ver_k["passed"] is False
    assert ver_k["k_consistent"] is False


def test_verify_result_passes_valid_result():
    g = _triangle()
    good = Result(
        algorithm="Backtracking",
        success=True,
        colouring={"A": 0, "B": 1, "C": 2},
        k_used=3,
        conflicts=0,
        time_ms=0.5,
        iterations=6,
    )
    ver = verify_result(g, good, known_chi=3)
    assert ver["passed"] is True
    assert ver["errors"] == []
    assert ver["actual_valid"] is True
    assert ver["is_optimal"] is True


def test_run_with_metrics_mock_solver_and_params_immutability():
    g = _triangle()
    caller_params = GAParams(pop_size=20, generations=10, seed=99)

    def mock_stochastic_solver(graph: Graph, params: GAParams) -> Result:
        if params.seed == 0:
            return Result(
                algorithm="MockEvo",
                success=True,
                colouring={"A": 0, "B": 1, "C": 2},
                k_used=3,
                conflicts=0,
                time_ms=1.0,
                iterations=4,
                history=[2, 1, 0],
            )
        if params.seed == 1:
            return Result(
                algorithm="MockEvo",
                success=True,
                colouring={"A": 0, "B": 1, "C": 2},
                k_used=4,
                conflicts=0,
                time_ms=2.0,
                iterations=6,
                history=[1, 0],
            )
        return Result(
            algorithm="MockEvo",
            success=False,
            colouring=None,
            k_used=3,
            conflicts=1,
            time_ms=3.0,
            iterations=10,
            history=[2, 1, 1],
        )

    metrics = run_with_metrics(
        mock_stochastic_solver,
        g,
        params=caller_params,
        seeds=[0, 1, 2],
        known_chi=3,
    )

    # Caller's GAParams must never be mutated
    assert caller_params.seed == 99

    assert metrics["algorithm"] == "MockEvo"
    assert metrics["runs"] == 3
    assert metrics["success_count"] == 2
    assert abs(metrics["success_rate"] - (2 / 3)) < 1e-9
    assert metrics["k_mean"] == 3.5
    assert metrics["k_min"] == 3
    assert metrics["k_max"] == 4
    assert abs(metrics["optimal_rate"] - (1 / 3)) < 1e-9
    assert metrics["honesty_passed"] is True
    assert metrics["time_ms_mean"] >= 0.0
    assert len(metrics["raw_results"]) == 3


def test_run_with_metrics_all_failures_returns_none_k_stats():
    g = _triangle()

    def failing_solver(graph: Graph, params: GAParams) -> Result:
        return Result(
            algorithm="FailEvo",
            success=False,
            colouring=None,
            k_used=3,
            conflicts=2,
            time_ms=1.0,
            iterations=10,
        )

    metrics = run_with_metrics(failing_solver, g, params=GAParams(), seeds=[0, 1], known_chi=3)
    assert metrics["success_count"] == 0
    assert metrics["success_rate"] == 0.0
    assert metrics["k_mean"] is None
    assert metrics["k_std"] is None
    assert metrics["k_min"] is None
    assert metrics["k_max"] is None
    assert metrics["optimal_rate"] == 0.0
    assert metrics["honesty_passed"] is True


def test_run_with_metrics_real_solvers_and_dataframe_builders():
    g = load_preset("exam_schedule")
    params = GAParams(pop_size=30, generations=60, seed=42)

    m_bt = run_with_metrics(solve_backtracking, g, timeout_s=5.0, known_chi=3)
    m_ga = run_with_metrics(solve_ga, g, params=params, seeds=[0, 1], known_chi=3)
    m_ma = run_with_metrics(solve_ma, g, params=params, seeds=[0, 1], known_chi=3)

    assert all(m["honesty_passed"] for m in (m_bt, m_ga, m_ma))
    assert m_bt["runs"] == 1
    assert m_ga["runs"] == 2 and m_ma["runs"] == 2

    comp_df = build_comparison_dataframe(
        [m_bt["raw_results"][0], m_ga["raw_results"][0], m_ma["raw_results"][0]],
        known_chi=3,
    )
    assert list(comp_df.columns) == [
        "Algorithm",
        "Colours (k)",
        "Conflicts",
        "Time (ms)",
        "Iterations",
        "Backtracks",
        "Valid",
        "Timed Out",
        "Optimal?",
    ]
    assert len(comp_df) == 3
    assert all(comp_df["Valid"])

    sum_df = build_summary_dataframe([m_bt, m_ga, m_ma])
    assert len(sum_df) == 3
    for col in [
        "Algorithm",
        "Runs",
        "Success Rate (%)",
        "Colours (mean ± std)",
        "Time ms (mean ± std)",
        "Honesty Passed",
        "k_mean",
        "time_ms_mean",
    ]:
        assert col in sum_df.columns
    assert all(sum_df["Honesty Passed"])

    # Empty input handling
    assert isinstance(build_comparison_dataframe([]), pd.DataFrame)
    assert build_comparison_dataframe([]).empty
    assert isinstance(build_summary_dataframe([]), pd.DataFrame)
    assert build_summary_dataframe([]).empty


def test_build_comparison_dataframe_with_graph_catches_dishonest_result():
    g = _triangle()
    dishonest = Result(
        algorithm="FakeGA",
        success=True,
        colouring={"A": 0, "B": 0, "C": 1},  # A-B conflict despite reported conflicts=0
        k_used=2,
        conflicts=0,
        time_ms=1.2,
        iterations=5,
    )
    df = build_comparison_dataframe([dishonest], known_chi=3, graph=g)
    assert bool(df.loc[0, "Valid"]) is False
    assert int(df.loc[0, "Conflicts"]) == 1
    assert df.loc[0, "Optimal?"] == "No"


def test_aggregate_convergence_histories_forward_fill():
    r1 = Result("MA", True, {}, 3, 0, 1.0, 2, history=[4, 0])
    r2 = Result("MA", True, {}, 3, 0, 1.0, 4, history=[6, 2, 1, 0])
    gens, means, stds = aggregate_convergence_histories([r1, r2])
    assert gens == [0, 1, 2, 3]
    assert means == [5.0, 1.0, 0.5, 0.0]
    assert len(stds) == 4
    assert aggregate_convergence_histories([]) == ([], [], [])
