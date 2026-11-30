from pathlib import Path

import pandas as pd

import benchmark
from metrics import (
    build_comparison_dataframe,
    build_summary_dataframe,
    run_with_metrics,
    verify_result,
)
from src.backtracking import solve_backtracking
from src.common import GAParams
from src.ga import solve_ga
from src.graph_model import parse_dimacs, parse_text, random_graph
from src.ma import solve_ma


ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

EXAM_RAW_TEXT = """# 7-course exam schedule (chi = 3)
A B
A C
A D
B C
B E
C D
C E
D F
E F
E G
F G
"""


def test_end_to_end_exam_schedule_pipeline_and_csv_export(tmp_path):
    g = parse_text(EXAM_RAW_TEXT)
    assert len(g.vertices) == 7
    assert len(g.edges) == 11

    params = GAParams(pop_size=30, generations=80, patience=40, seed=42)
    results = [
        solve_backtracking(g, timeout_s=5.0),
        solve_ga(g, params),
        solve_ma(g, params),
    ]

    for res in results:
        ver = verify_result(g, res, known_chi=3)
        assert ver["passed"] is True, ver["errors"]
        assert res.success is True
        assert res.k_used == 3

    df = build_comparison_dataframe(results, known_chi=3)
    csv_path = tmp_path / "comparison.csv"
    df.to_csv(csv_path, index=False, encoding="utf-8")

    assert csv_path.exists() and csv_path.stat().st_size > 0
    reloaded = pd.read_csv(csv_path)
    assert list(reloaded["Algorithm"]) == ["Backtracking", "GA", "MA"]
    assert list(reloaded["Optimal?"]) == ["Yes", "Yes", "Yes"]
    assert all(reloaded["Conflicts"] == 0)


def test_end_to_end_data_files_multi_seed_summary_csv(tmp_path):
    exam_g = parse_text((DATA_DIR / "exam_schedule.txt").read_text(encoding="utf-8"))
    k5_g = parse_dimacs((DATA_DIR / "complete_k5.col").read_text(encoding="utf-8"))

    params = GAParams(pop_size=30, generations=60, patience=30)
    seeds = [0, 1]

    for graph, chi in [(exam_g, 3), (k5_g, 5)]:
        metrics = [
            run_with_metrics(solve_backtracking, graph, timeout_s=5.0, known_chi=chi),
            run_with_metrics(solve_ga, graph, params=params, seeds=seeds, known_chi=chi),
            run_with_metrics(solve_ma, graph, params=params, seeds=seeds, known_chi=chi),
        ]
        summary_df = build_summary_dataframe(metrics)
        out_csv = tmp_path / f"summary_chi{chi}.csv"
        summary_df.to_csv(out_csv, index=False, encoding="utf-8")
        assert out_csv.exists() and out_csv.stat().st_size > 0
        loaded = pd.read_csv(out_csv)
        assert len(loaded) == 3
        assert all(loaded["Honesty Passed"])


def test_dimacs_benchmark_skips_gracefully_when_no_col_files(tmp_path):
    empty_data = tmp_path / "empty_data"
    empty_data.mkdir()
    out_dir = tmp_path / "results"
    res = benchmark.run_dimacs_benchmark(
        seeds=[0],
        params=GAParams(pop_size=10, generations=10),
        timeout_s=2.0,
        data_dir=empty_data,
        results_dir=out_dir,
    )
    assert res is None


def test_evaluate_graph_runs_backtracking_only_once_when_known_chi_is_none(monkeypatch):
    g = random_graph(10, 0.3, seed=42)
    calls = 0
    real_bt = solve_backtracking

    def counted_bt(graph, timeout_s: float = 10.0):
        nonlocal calls
        calls += 1
        return real_bt(graph, timeout_s=timeout_s)

    monkeypatch.setattr(benchmark, "solve_backtracking", counted_bt)

    metrics, inferred_chi = benchmark._evaluate_graph_all_solvers(
        g,
        seeds=[0, 1],
        params=GAParams(pop_size=20, generations=30, patience=15),
        timeout_s=5.0,
        known_chi=None,
    )
    assert calls == 1
    assert inferred_chi is not None
    assert metrics[0]["optimal_rate"] == 1.0
    assert all(m["honesty_passed"] for m in metrics)


def test_fixed_k_convergence_and_empty_sizes_and_dynamic_p_plot(tmp_path):
    g = random_graph(12, 0.5, seed=7)
    params = GAParams(pop_size=20, generations=25, patience=15)
    ga_res, ma_res = benchmark.run_fixed_k_convergence(g, k=4, seeds=[0, 1], params=params)
    assert len(ga_res) == 2 and len(ma_res) == 2
    assert all(r.k_used == 4 and len(r.history) >= 1 for r in ga_res + ma_res)

    empty_df, empty_conv = benchmark.run_scalability_benchmark(
        seeds=[0],
        params=params,
        timeout_s=2.0,
        sizes=(),
        results_dir=tmp_path,
    )
    assert empty_df.empty and empty_conv == {}

    scal_df, conv_data = benchmark.run_scalability_benchmark(
        seeds=[0, 1],
        params=params,
        timeout_s=2.0,
        sizes=(10,),
        p=0.5,
        results_dir=tmp_path,
    )
    assert float(scal_df["Edge_p"].iloc[0]) == 0.5
    p_time = tmp_path / "t.png"
    p_k = tmp_path / "k.png"
    p_conv = tmp_path / "c.png"
    benchmark._plot_scalability_time(scal_df, p_time)
    benchmark._plot_scalability_k(scal_df, p_k)
    benchmark._plot_convergence(conv_data, p_conv)
    assert all(p.exists() and p.stat().st_size > 0 for p in (p_time, p_k, p_conv))
