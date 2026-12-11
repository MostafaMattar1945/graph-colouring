"""benchmark"""
from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import argparse
import dataclasses
import random
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from metrics import (
    aggregate_convergence_histories,
    build_summary_dataframe,
    run_with_metrics,
    verify_result,
)
from src.backtracking import solve_backtracking
from src.common import GAParams, Result
from src.ga import solve_ga, solve_ga_fixed_k
from src.graph_model import (
    EXPECTED_CHI,
    greedy_upper_bound,
    list_presets,
    load_preset,
    parse_dimacs,
    random_graph,
)
from src.ma import solve_ma, solve_ma_fixed_k


ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
RESULTS_DIR = ROOT / "results"

ALGO_COLORS = {
    "Backtracking": "#4E79A7",
    "GA": "#F28E2B",
    "MA": "#59A14F",
}
ALGO_MARKERS = {
    "Backtracking": "s",
    "GA": "o",
    "MA": "^",
}


def _evaluate_graph_all_solvers(
    graph: Any,
    seeds: List[int],
    params: GAParams,
    timeout_s: float,
    known_chi: Optional[int] = None,
) -> Tuple[List[Dict[str, Any]], Optional[int]]:
    bt_metrics = run_with_metrics(
        solve_backtracking,
        graph,
        timeout_s=timeout_s,
        known_chi=known_chi,
    )

    inferred_chi = known_chi
    if (
        inferred_chi is None
        and bt_metrics["timed_out_count"] == 0
        and bt_metrics["success_count"] > 0
        and bt_metrics["k_mean"] is not None
    ):
        inferred_chi = int(bt_metrics["k_mean"])
        re_verifications = [
            verify_result(graph, r, known_chi=inferred_chi)
            for r in bt_metrics["raw_results"]
        ]
        bt_metrics["verifications"] = re_verifications
        bt_metrics["honesty_passed"] = all(v["passed"] for v in re_verifications)
        bt_runs = bt_metrics["runs"]
        bt_opt = sum(
            1
            for r, v in zip(bt_metrics["raw_results"], re_verifications)
            if r.success and v["actual_valid"] and r.k_used == inferred_chi
        )
        bt_metrics["optimal_rate"] = bt_opt / bt_runs if bt_runs > 0 else 0.0

    ga_metrics = run_with_metrics(
        solve_ga,
        graph,
        params=params,
        seeds=seeds,
        known_chi=inferred_chi,
    )
    ma_metrics = run_with_metrics(
        solve_ma,
        graph,
        params=params,
        seeds=seeds,
        known_chi=inferred_chi,
    )

    return [bt_metrics, ga_metrics, ma_metrics], inferred_chi


def run_presets_benchmark(
    seeds: List[int],
    params: GAParams,
    timeout_s: float,
    results_dir: Path = RESULTS_DIR,
) -> pd.DataFrame:
    results_dir.mkdir(parents=True, exist_ok=True)
    frames: List[pd.DataFrame] = []

    print("\n=== Suite A: Built-in Presets Benchmark ===")
    for name in list_presets():
        g = load_preset(name)
        chi = EXPECTED_CHI[name]
        metric_list, _ = _evaluate_graph_all_solvers(
            g, seeds=seeds, params=params, timeout_s=timeout_s, known_chi=chi
        )
        df = build_summary_dataframe(metric_list)
        df.insert(0, "Known_chi", chi)
        df.insert(0, "Edges", len(g.edges))
        df.insert(0, "Vertices", len(g.vertices))
        df.insert(0, "Graph", name)
        frames.append(df)

        for m in metric_list:
            k_str = f"{m['k_mean']:.2f}" if m["k_mean"] is not None else "N/A"
            print(
                f"  {name:14} | {m['algorithm']:12} | succ={m['success_rate']*100:5.1f}% "
                f"| k={k_str} (chi={chi}) | time={m['time_ms_mean']:7.2f} ms "
                f"| honest={m['honesty_passed']}"
            )

    presets_df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    out_csv = results_dir / "benchmark_presets.csv"
    presets_df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print(f"Saved -> {out_csv}")
    return presets_df


def run_fixed_k_convergence(
    graph: Any,
    k: int,
    seeds: List[int],
    params: GAParams,
) -> Tuple[List[Result], List[Result]]:
    ga_results: List[Result] = []
    ma_results: List[Result] = []
    vertices = graph.vertices

    for s in seeds:
        run_params = dataclasses.replace(params, seed=s)

        for algo_name, fixed_fn, bucket in (
            ("GA", solve_ga_fixed_k, ga_results),
            ("MA", solve_ma_fixed_k, ma_results),
        ):
            t0 = time.perf_counter()
            stats: Dict[str, Any] = {}
            best_ind, history, gens_used = fixed_fn(
                graph, k, run_params, random.Random(s), stats=stats
            )
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            colouring = dict(zip(vertices, best_ind))
            conflicts = graph.count_conflicts(colouring)
            valid = bool(conflicts == 0 and graph.is_valid(colouring))
            bucket.append(
                Result(
                    algorithm=algo_name,
                    success=valid,
                    colouring=colouring if valid else None,
                    k_used=k,
                    conflicts=conflicts,
                    time_ms=elapsed_ms,
                    iterations=gens_used,
                    history=list(history),
                    avg_history=list(stats.get("avg_history", [])),
                )
            )

    return ga_results, ma_results


def run_scalability_benchmark(
    seeds: List[int],
    params: GAParams,
    timeout_s: float,
    sizes: Sequence[int] = (10, 20, 30, 50),
    p: float = 0.3,
    graph_seed: int = 42,
    results_dir: Path = RESULTS_DIR,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    results_dir.mkdir(parents=True, exist_ok=True)
    if not sizes:
        return pd.DataFrame(), {}

    frames: List[pd.DataFrame] = []
    convergence_data: Dict[str, Any] = {}
    target_conv_n = max(sizes)  # largest graph: GA and MA behave differently there

    print(f"\n=== Suite B: Scalability Benchmark G(n, p={p}, graph_seed={graph_seed}) ===")
    for n in sizes:
        g = random_graph(n, p, seed=graph_seed)
        metric_list, inferred_chi = _evaluate_graph_all_solvers(
            g, seeds=seeds, params=params, timeout_s=timeout_s, known_chi=None
        )
        df = build_summary_dataframe(metric_list)
        df.insert(0, "Known_chi", inferred_chi if inferred_chi is not None else "Unknown")
        df.insert(0, "Edge_p", p)
        df.insert(0, "Edges", len(g.edges))
        df.insert(0, "Vertices", len(g.vertices))
        df.insert(0, "Graph", f"random_n{n}_p{p}")
        frames.append(df)

        if n == target_conv_n:
            conv_k = inferred_chi if inferred_chi is not None else greedy_upper_bound(g)
            ga_conv, ma_conv = run_fixed_k_convergence(g, conv_k, seeds, params)
            convergence_data = {
                "n": n,
                "m": len(g.edges),
                "p": p,
                "graph_seed": graph_seed,
                "k": conv_k,
                "num_seeds": len(seeds),
                "ga_results": ga_conv,
                "ma_results": ma_conv,
            }

        for m in metric_list:
            k_str = f"{m['k_mean']:.2f}" if m["k_mean"] is not None else "N/A"
            chi_str = str(inferred_chi) if inferred_chi is not None else "?"
            print(
                f"  n={n:2} (m={len(g.edges):3}, chi={chi_str}) | {m['algorithm']:12} "
                f"| succ={m['success_rate']*100:5.1f}% | k={k_str} "
                f"| time={m['time_ms_mean']:8.2f} ms | to={m['timed_out_count']} "
                f"| honest={m['honesty_passed']}"
            )

    scalability_df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    out_csv = results_dir / "benchmark_scalability.csv"
    scalability_df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print(f"Saved -> {out_csv}")
    return scalability_df, convergence_data


def run_dimacs_benchmark(
    seeds: List[int],
    params: GAParams,
    timeout_s: float,
    data_dir: Path = DATA_DIR,
    results_dir: Path = RESULTS_DIR,
) -> Optional[pd.DataFrame]:
    results_dir.mkdir(parents=True, exist_ok=True)
    col_files = sorted(data_dir.glob("*.col")) if data_dir.exists() else []
    if not col_files:
        print(f"\n=== Suite C: DIMACS Benchmark ===\n  No .col files found in {data_dir}; skipping.")
        return None

    frames: List[pd.DataFrame] = []
    print("\n=== Suite C: DIMACS .col Benchmark ===")
    for col_path in col_files:
        g = parse_dimacs(col_path.read_text(encoding="utf-8"))
        metric_list, inferred_chi = _evaluate_graph_all_solvers(
            g, seeds=seeds, params=params, timeout_s=timeout_s, known_chi=None
        )
        df = build_summary_dataframe(metric_list)
        df.insert(0, "Known_chi", inferred_chi if inferred_chi is not None else "Unknown")
        df.insert(0, "Edges", len(g.edges))
        df.insert(0, "Vertices", len(g.vertices))
        df.insert(0, "Graph", col_path.stem)
        frames.append(df)

        for m in metric_list:
            k_str = f"{m['k_mean']:.2f}" if m["k_mean"] is not None else "N/A"
            print(
                f"  {col_path.name:16} | {m['algorithm']:12} | succ={m['success_rate']*100:5.1f}% "
                f"| k={k_str} | time={m['time_ms_mean']:7.2f} ms | honest={m['honesty_passed']}"
            )

    dimacs_df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    out_csv = results_dir / "benchmark_dimacs.csv"
    dimacs_df.to_csv(out_csv, index=False, encoding="utf-8-sig")
    print(f"Saved -> {out_csv}")
    return dimacs_df


def _plot_presets(presets_df: pd.DataFrame, out_path: Path) -> None:
    presets = list(dict.fromkeys(presets_df["Graph"].tolist()))
    available_algos = set(presets_df["Algorithm"].tolist())
    algos = [a for a in ("Backtracking", "GA", "MA") if a in available_algos]
    x = np.arange(len(presets))
    width = 0.25 if len(algos) >= 3 else 0.35

    fig, (ax_k, ax_t) = plt.subplots(1, 2, figsize=(14, 5.2))

    # Left subplot: Mean colours (k) vs known chi
    for idx, algo in enumerate(algos):
        sub = presets_df[presets_df["Algorithm"] == algo].set_index("Graph")
        means = [
            float(sub.loc[p, "k_mean"])
            if p in sub.index and pd.notna(sub.loc[p, "k_mean"])
            else np.nan
            for p in presets
        ]
        stds = [
            float(sub.loc[p, "k_std"])
            if p in sub.index and pd.notna(sub.loc[p, "k_std"])
            else 0.0
            for p in presets
        ]
        offset = (idx - (len(algos) - 1) / 2.0) * width
        ax_k.bar(
            x + offset,
            means,
            width,
            yerr=stds,
            capsize=3,
            label=algo,
            color=ALGO_COLORS[algo],
            edgecolor="#222222",
            linewidth=0.6,
        )

    known_chis = [
        float(presets_df[presets_df["Graph"] == p]["Known_chi"].iloc[0])
        for p in presets
    ]
    ax_k.plot(
        x,
        known_chis,
        linestyle="--",
        marker="D",
        color="#222222",
        markersize=5,
        linewidth=1.2,
        label="True chi(G)",
    )
    ax_k.set_xticks(x)
    ax_k.set_xticklabels(presets, rotation=20, ha="right")
    ax_k.set_ylabel("Colours Found (k)")
    ax_k.set_title("Preset Graphs: Colours Used vs. True chi(G)")
    ax_k.grid(axis="y", linestyle="--", alpha=0.45)
    ax_k.legend(fontsize=8.5)

    # Right subplot: Mean runtime (ms), log scale
    for idx, algo in enumerate(algos):
        sub = presets_df[presets_df["Algorithm"] == algo].set_index("Graph")
        times = [
            max(float(sub.loc[p, "time_ms_mean"]), 1e-3)
            if p in sub.index and pd.notna(sub.loc[p, "time_ms_mean"])
            else 1e-3
            for p in presets
        ]
        offset = (idx - (len(algos) - 1) / 2.0) * width
        ax_t.bar(
            x + offset,
            times,
            width,
            label=algo,
            color=ALGO_COLORS[algo],
            edgecolor="#222222",
            linewidth=0.6,
        )

    ax_t.set_yscale("log")
    ax_t.set_xticks(x)
    ax_t.set_xticklabels(presets, rotation=20, ha="right")
    ax_t.set_ylabel("Execution Time (ms, log scale)")
    ax_t.set_title("Preset Graphs: Mean Runtime Comparison")
    ax_t.grid(axis="y", linestyle="--", alpha=0.45)
    ax_t.legend(fontsize=8.5)

    fig.suptitle("Suite A — Built-in Presets Benchmark (BT vs. GA vs. MA)", fontweight="bold")
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def _plot_scalability_time(scalability_df: pd.DataFrame, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    algos = ["Backtracking", "GA", "MA"]

    for algo in algos:
        sub = scalability_df[scalability_df["Algorithm"] == algo].sort_values("Vertices")
        ns = sub["Vertices"].astype(int).tolist()
        ts = [max(float(v), 1e-3) for v in sub["time_ms_mean"].tolist()]
        ax.plot(
            ns,
            ts,
            marker=ALGO_MARKERS[algo],
            color=ALGO_COLORS[algo],
            linewidth=2.0,
            markersize=6,
            label=algo,
        )
        for n_val, t_val, to_cnt in zip(ns, ts, sub["Timed Out"].tolist()):
            if int(to_cnt) > 0:
                ax.annotate(
                    "Timeout",
                    (n_val, t_val),
                    textcoords="offset points",
                    xytext=(0, 8),
                    ha="center",
                    fontsize=8,
                    color=ALGO_COLORS[algo],
                    fontweight="bold",
                )

    p_str = (
        f"{float(scalability_df['Edge_p'].iloc[0]):g}"
        if "Edge_p" in scalability_df.columns and not scalability_df.empty
        else "?"
    )

    ax.set_yscale("log")
    ax.set_xlabel("Number of Vertices (n)")
    ax.set_ylabel("Mean Execution Time (ms, log scale)")
    ax.set_title(f"Suite B — Runtime Scaling on Random Graphs G(n, p={p_str})")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def _plot_scalability_k(scalability_df: pd.DataFrame, out_path: Path) -> None:
    fig, ax = plt.subplots(figsize=(8.0, 4.8))
    algos = ["Backtracking", "GA", "MA"]

    for algo in algos:
        sub = scalability_df[scalability_df["Algorithm"] == algo].sort_values("Vertices")
        valid_rows = sub[sub["k_mean"].notna()]
        if valid_rows.empty:
            continue
        ns = valid_rows["Vertices"].astype(int).tolist()
        ks = valid_rows["k_mean"].astype(float).tolist()
        stds = [
            float(s) if pd.notna(s) else 0.0
            for s in valid_rows["k_std"].tolist()
        ]
        missing_count = len(sub) - len(valid_rows)
        label = algo if missing_count == 0 else f"{algo} ({missing_count} size(s) unsolved)"
        ax.errorbar(
            ns,
            ks,
            yerr=stds,
            marker=ALGO_MARKERS[algo],
            color=ALGO_COLORS[algo],
            linewidth=2.0,
            markersize=6,
            capsize=4,
            label=label,
        )

    p_str = (
        f"{float(scalability_df['Edge_p'].iloc[0]):g}"
        if "Edge_p" in scalability_df.columns and not scalability_df.empty
        else "?"
    )

    ax.set_xlabel("Number of Vertices (n)")
    ax.set_ylabel("Mean Colours Used (k ± std)")
    ax.set_title(f"Suite B — Solution Quality Scaling on Random Graphs G(n, p={p_str})")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)


def _draw_convergence(ax, results: Sequence[Result], algo: str, label: str, common_len: int) -> None:
    """One algorithm on one axes: thin line per seed, bold mean +/- std band,
    dashed mean of the population average."""
    color = ALGO_COLORS[algo]
    for r in results:
        if r.history:
            h = list(r.history) + [r.history[-1]] * (common_len - len(r.history))
            ax.plot(range(len(h)), h, color=color, alpha=0.18, linewidth=0.8)
    gens, mean, std = aggregate_convergence_histories(results, target_length=common_len)
    if gens:
        m, sd = np.array(mean), np.array(std)
        ax.plot(gens, m, color=color, linewidth=2.2, label=f"{label} - best (mean)")
        ax.fill_between(gens, np.maximum(m - sd, 0.0), m + sd, color=color, alpha=0.18)
    avg_runs = [r.avg_history for r in results if r.avg_history]
    if avg_runs:
        length = max(common_len, max(len(a) for a in avg_runs))
        padded = [list(a) + [a[-1]] * (length - len(a)) for a in avg_runs]
        ax.plot(range(length), np.mean(np.array(padded, dtype=float), axis=0),
                color=color, linestyle="--", linewidth=1.5, label=f"{label} - population average")
    ax.set_xlabel("Generation")
    ax.set_ylabel("Conflicts (monochromatic edges)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(fontsize=8.5)


def _plot_convergence(convergence_data: Dict[str, Any], out_dir: Path) -> List[Path]:
    """Writes three figures: GA alone, MA alone, and both side by side (same y axis)."""
    ga_results = convergence_data.get("ga_results", [])
    ma_results = convergence_data.get("ma_results", [])
    n = convergence_data.get("n", "?")
    m = convergence_data.get("m", "?")
    conv_k = convergence_data.get("k", "?")
    num_seeds = convergence_data.get("num_seeds", max(len(ga_results), len(ma_results)))
    subtitle = f"G(n={n}, m={m}), k={conv_k}, {num_seeds} seeds"

    lens = [len(r.history) for r in ga_results + ma_results if r.history]
    common_len = max(lens) if lens else 1
    top = max([max(r.avg_history or r.history or [0]) for r in ga_results + ma_results] + [1]) * 1.05

    paths: List[Path] = []
    for algo, results, label in (("GA", ga_results, "GA"), ("MA", ma_results, "MA (GA + local search)")):
        fig, ax = plt.subplots(figsize=(7.6, 4.6))
        _draw_convergence(ax, results, algo, label, common_len)
        ax.set_ylim(0, top)
        ax.set_title(f"{algo} convergence - {subtitle}")
        fig.tight_layout()
        p = out_dir / f"plot_convergence_{algo.lower()}.png"
        fig.savefig(p, dpi=150, bbox_inches="tight")
        plt.close(fig)
        paths.append(p)

    fig, (ax_g, ax_m) = plt.subplots(1, 2, figsize=(14, 4.6), sharey=True)
    _draw_convergence(ax_g, ga_results, "GA", "GA", common_len)
    _draw_convergence(ax_m, ma_results, "MA", "MA (GA + local search)", common_len)
    ax_g.set_ylim(0, top)
    ax_g.set_title("GA")
    ax_m.set_title("MA")
    fig.suptitle(f"Suite D - fixed-k convergence, {subtitle}", fontweight="bold")
    fig.tight_layout()
    p = out_dir / "plot_convergence_ga_vs_ma.png"
    fig.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    paths.append(p)
    return paths


def generate_plots(
    presets_df: pd.DataFrame,
    scalability_df: pd.DataFrame,
    convergence_data: Dict[str, Any],
    results_dir: Path = RESULTS_DIR,
) -> List[Path]:
    results_dir.mkdir(parents=True, exist_ok=True)
    generated: List[Path] = []

    if not presets_df.empty:
        p1 = results_dir / "plot_presets_k_and_time.png"
        _plot_presets(presets_df, p1)
        generated.append(p1)

    if not scalability_df.empty:
        p2 = results_dir / "plot_scalability_time.png"
        _plot_scalability_time(scalability_df, p2)
        generated.append(p2)

        p3 = results_dir / "plot_scalability_k.png"
        _plot_scalability_k(scalability_df, p3)
        generated.append(p3)

    if convergence_data:
        generated.extend(_plot_convergence(convergence_data, results_dir))

    print("\n=== Suite D: Generated Plots ===")
    for path in generated:
        print(f"  Saved -> {path}")
    return generated


def parse_args(argv: Optional[Sequence[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Automated M6 Benchmark Suite for Graph Colouring (BT vs. GA vs. MA)."
    )
    parser.add_argument(
        "--quick",
        action="store_true",
        help="Fast smoke mode (3 seeds, smaller GA/MA budget, 5s BT timeout).",
    )
    parser.add_argument(
        "--seeds",
        type=int,
        default=None,
        help="Override number of random seeds (default: 10 full, 3 --quick).",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=None,
        help="Override Backtracking timeout in seconds (default: 10.0 full, 5.0 --quick).",
    )
    parser.add_argument(
        "--sizes",
        type=int,
        nargs="+",
        default=None,
        help="Vertex counts for the scalability suite (default: 10 20 30 50). "
        "Try '--sizes 30 60 90 120 --p 0.5' to see Backtracking hit its timeout.",
    )
    parser.add_argument("--p", type=float, default=0.3, help="Edge probability of the random graphs (default 0.3).")
    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> None:
    args = parse_args(argv)

    if args.quick:
        num_seeds = args.seeds if args.seeds is not None else 3
        timeout_s = args.timeout if args.timeout is not None else 5.0
        params = GAParams(pop_size=30, generations=80, patience=40)
    else:
        num_seeds = args.seeds if args.seeds is not None else 10
        timeout_s = args.timeout if args.timeout is not None else 10.0
        params = GAParams(pop_size=40, generations=120, patience=50)

    seeds = list(range(num_seeds))
    mode_label = "QUICK" if args.quick else "FULL"
    print(
        f"Running M6 Benchmark Suite [{mode_label}] "
        f"(seeds={seeds}, pop={params.pop_size}, gens={params.generations}, bt_timeout={timeout_s}s)"
    )

    presets_df = run_presets_benchmark(seeds=seeds, params=params, timeout_s=timeout_s)
    scalability_df, convergence_data = run_scalability_benchmark(
        seeds=seeds,
        params=params,
        timeout_s=timeout_s,
        sizes=tuple(args.sizes) if args.sizes else (10, 20, 30, 50),
        p=args.p,
    )
    run_dimacs_benchmark(seeds=seeds, params=params, timeout_s=timeout_s)
    generate_plots(presets_df, scalability_df, convergence_data)


if __name__ == "__main__":
    main()
