
"""ablation.py - effect of each GA/MA design choice (one factor at a time).

Every experiment runs the fixed-k GA/MA on the same random graph with the same
seeds, so the only thing that changes between two bars of a plot is the factor
being studied.

Factors: selection, crossover, mutation, mutation_rate, population, elitism,
         survivor, local_search

Usage:
    python ablation.py
    python ablation.py --quick
    python ablation.py --factors selection crossover
    python ablation.py --algo ma

Outputs (results/): ablation_<factor>.csv / .png and ablation_all.csv
"""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")

import argparse
import dataclasses
import random
import statistics
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.backtracking import solve_backtracking
from src.common import GAParams
from src.ga import solve_ga_fixed_k
from src.graph_model import random_graph
from src.ma import solve_ma_fixed_k


RESULTS_DIR = Path(__file__).resolve().parent / "results"

# Each factor: list of (label, algorithm override or None, GAParams overrides)
Level = Tuple[str, Optional[str], Dict[str, Any]]


def build_factors() -> Dict[str, List[Level]]:
    return {
        "selection": [
            ("tournament", None, {"selection": "tournament"}),
            ("roulette", None, {"selection": "roulette"}),
            ("rank", None, {"selection": "rank"}),
        ],
        "crossover": [
            ("one_point", None, {"crossover": "one_point"}),
            ("two_point", None, {"crossover": "two_point"}),
            ("uniform", None, {"crossover": "uniform"}),
        ],
        "mutation": [
            ("random", None, {"mutation": "random"}),
            ("conflict-directed", None, {"mutation": "conflict"}),
        ],
        "mutation_rate": [
            (f"{r:g}", None, {"mutation_rate": r})
            for r in (0.0, 0.01, 0.05, 0.1, 0.2)
        ],
        "population": [
            (str(p), None, {"pop_size": p})
            for p in (10, 25, 50, 100, 200)
        ],
        "elitism": [
            (
                f"elite={e}",
                None,
                {"survivor": "generational", "elite_count": e},
            )
            for e in (0, 1, 2, 5, 10)
        ],
        "survivor": [
            (
                "generational+elite2",
                None,
                {"survivor": "generational", "elite_count": 2},
            ),
            ("mu+lambda", None, {"survivor": "mu_plus_lambda"}),
        ],
        # GA (no local search) vs MA with different local-search budgets
        "local_search": [
            ("GA (no LS)", "ga", {}),
            ("MA ls_iter=1", "ma", {"ls_iterations": 1}),
            ("MA ls_iter=5", "ma", {"ls_iterations": 5}),
            ("MA ls_iter=20", "ma", {"ls_iterations": 20}),
            ("MA rate=0.25", "ma", {"ls_rate": 0.25}),
            ("MA rate=0.5", "ma", {"ls_rate": 0.5}),
        ],
    }


def run_level(
    g,
    k,
    base: GAParams,
    algo: str,
    seeds: Sequence[int],
) -> Dict[str, Any]:

    fixed_fn = solve_ga_fixed_k if algo == "ga" else solve_ma_fixed_k

    finals: List[int] = []
    gens_solved: List[int] = []
    evals: List[int] = []
    times: List[float] = []
    histories: List[List[int]] = []

    for s in seeds:
        params = dataclasses.replace(base, seed=s)

        t0 = time.perf_counter()
        _, history, gens = fixed_fn(
            g, k, params, random.Random(s)
        )
        times.append((time.perf_counter() - t0) * 1000.0)

        finals.append(history[-1])

        if params.survivor == "mu_plus_lambda":
            evaluation_count = params.pop_size * (1 + 3 * (gens - 1))
        else:
            evaluation_count = gens * params.pop_size

        evals.append(evaluation_count)
        histories.append(history)

        if history[-1] == 0:
            gens_solved.append(gens)

    runs = len(seeds)

    return {
        "runs": runs,
        "success_rate": 100.0 * len(gens_solved) / runs,
        "final_conflicts_mean": statistics.mean(finals),
        "final_conflicts_std": (
            statistics.stdev(finals) if runs > 1 else 0.0
        ),
        "gens_to_solve_mean": (
            statistics.mean(gens_solved)
            if gens_solved
            else float("nan")
        ),
        "evaluations_mean": statistics.mean(evals),
        "time_ms_mean": statistics.mean(times),
        "histories": histories,
    }


def mean_curve(
    histories: List[List[int]],
    target_length: int,
) -> np.ndarray:
    """Calculate the mean convergence curve over all runs.

    Short histories are extended using their final best-conflict value.
    This keeps solved runs at zero until the end of the plot.
    """

    padded = []

    for history in histories:
        values = list(history)

        if not values:
            continue

        if len(values) < target_length:
            values.extend(
                [values[-1]] * (target_length - len(values))
            )
        else:
            values = values[:target_length]

        padded.append(values)

    if not padded:
        return np.array([], dtype=float)

    return np.mean(np.array(padded, dtype=float), axis=0)


def plot_factor(
    name: str,
    rows: List[Dict[str, Any]],
    out_path: Path,
    title_extra: str,
    generations: int,
) -> None:

    labels = [r["level"] for r in rows]
    x = np.arange(len(labels))

    fig, (ax_s, ax_f, ax_c) = plt.subplots(
        1,
        3,
        figsize=(17, 4.6),
        gridspec_kw={"width_ratios": [1, 1, 1.4]},
    )

    # Success rate
    ax_s.bar(
        x,
        [r["success_rate"] for r in rows],
        color="#4E79A7",
        edgecolor="#222",
        linewidth=0.6,
    )
    ax_s.set_ylabel("Success rate (%)")
    ax_s.set_ylim(0, 105)
    ax_s.set_title("Runs that reached 0 conflicts")

    # Final conflicts
    ax_f.bar(
        x,
        [r["final_conflicts_mean"] for r in rows],
        yerr=[r["final_conflicts_std"] for r in rows],
        capsize=3,
        color="#E15759",
        edgecolor="#222",
        linewidth=0.6,
    )
    ax_f.set_ylabel("Final conflicts (mean ± std)")
    ax_f.set_title("Final solution quality (lower is better)")

    for ax in (ax_s, ax_f):
        ax.set_xticks(x)
        ax.set_xticklabels(
            labels,
            rotation=25,
            ha="right",
        )
        ax.grid(
            axis="y",
            linestyle="--",
            alpha=0.45,
        )

    # Convergence curves
    for r in rows:
        curve = mean_curve(
            r["histories"],
            generations,
        )

        if len(curve) > 0:
            ax_c.plot(
                range(1, len(curve) + 1),
                curve,
                linewidth=1.8,
                label=r["level"],
            )

    ax_c.set_xlabel("Generation")
    ax_c.set_ylabel("Best conflicts (mean over seeds)")
    ax_c.set_title("Convergence")
    ax_c.set_xlim(1, generations)
    ax_c.grid(
        True,
        linestyle="--",
        alpha=0.5,
    )
    ax_c.legend(fontsize=8)

    fig.suptitle(
        f"Ablation: {name}   [{title_extra}]",
        fontweight="bold",
    )

    fig.tight_layout()
    fig.savefig(
        out_path,
        dpi=150,
        bbox_inches="tight",
    )
    plt.close(fig)


def parse_args(
    argv: Optional[Sequence[str]] = None,
) -> argparse.Namespace:

    parser = argparse.ArgumentParser(
        description="GA/MA one-factor-at-a-time ablation study."
    )

    parser.add_argument(
        "--quick",
        action="store_true",
        help="5 seeds, 60 generations.",
    )
    parser.add_argument("--seeds", type=int, default=None)
    parser.add_argument("--generations", type=int, default=None)
    parser.add_argument(
        "--factors",
        nargs="+",
        default=None,
        help="subset of factors to run",
    )
    parser.add_argument(
        "--algo",
        choices=["ga", "ma"],
        default="ga",
        help="base algorithm for every factor except local_search",
    )
    parser.add_argument(
        "--n",
        type=int,
        default=50,
        help="vertices of the random graph",
    )
    parser.add_argument(
        "--p",
        type=float,
        default=0.3,
        help="edge probability",
    )
    parser.add_argument(
        "--graph-seed",
        type=int,
        default=42,
    )
    parser.add_argument(
        "--k",
        type=int,
        default=None,
        help="number of colours (default: chi(G)+1 found by backtracking)",
    )

    return parser.parse_args(argv)


def main(argv: Optional[Sequence[str]] = None) -> None:

    args = parse_args(argv)

    num_seeds = (
        args.seeds
        if args.seeds is not None
        else (5 if args.quick else 20)
    )

    generations = (
        args.generations
        if args.generations is not None
        else (60 if args.quick else 150)
    )

    seeds = list(range(num_seeds))

    g = random_graph(
        args.n,
        args.p,
        seed=args.graph_seed,
    )

    if args.k is not None:
        k = args.k
        chi_note = f"k={args.k}"
    else:
        bt = solve_backtracking(
            g,
            timeout_s=20.0,
        )

        if bt.timed_out or bt.k_used is None:
            raise SystemExit(
                "Backtracking timed out; pass --k explicitly."
            )

        k = bt.k_used + 1
        chi_note = f"chi={bt.k_used}, k=chi+1={k}"

    # Population/patience are the defaults; patience == generations.
    base = GAParams(
        pop_size=50,
        generations=generations,
        patience=generations,
    )

    info = (
        f"G(n={args.n}, p={args.p}, seed={args.graph_seed}, "
        f"m={len(g.edges)}), {chi_note}, {num_seeds} seeds"
    )

    print(
        f"Ablation on {info}; "
        f"base algorithm = {args.algo.upper()}"
    )

    factors = build_factors()
    selected = args.factors or list(factors)

    unknown = [
        f for f in selected
        if f not in factors
    ]

    if unknown:
        raise SystemExit(
            f"Unknown factor(s): {unknown}. "
            f"Choose from {list(factors)}."
        )

    RESULTS_DIR.mkdir(
        parents=True,
        exist_ok=True,
    )

    all_frames: List[pd.DataFrame] = []

    for name in selected:
        rows: List[Dict[str, Any]] = []

        for label, algo_override, overrides in factors[name]:
            algo = algo_override or args.algo

            params = dataclasses.replace(
                base,
                **overrides,
            )

            res = run_level(
                g,
                k,
                params,
                algo,
                seeds,
            )

            res.update({
                "factor": name,
                "level": label,
                "algorithm": algo.upper(),
            })

            rows.append(res)

        df = pd.DataFrame([
            {
                c: v
                for c, v in r.items()
                if c != "histories"
            }
            for r in rows
        ])

        df = df[
            [
                "factor",
                "level",
                "algorithm",
                "runs",
                "success_rate",
                "final_conflicts_mean",
                "final_conflicts_std",
                "gens_to_solve_mean",
                "evaluations_mean",
                "time_ms_mean",
            ]
        ]

        df.to_csv(
            RESULTS_DIR / f"ablation_{name}.csv",
            index=False,
            encoding="utf-8-sig",
        )

        plot_factor(
            name,
            rows,
            RESULTS_DIR / f"ablation_{name}.png",
            info,
            generations,
        )

        all_frames.append(df)

        print(f"\n--- {name} ---")
        print(
            df.drop(columns=["factor", "runs"])
            .round(2)
            .to_string(index=False)
        )

    # Rebuild the combined CSV from all saved factor CSV files.
    # This also preserves results from factors run in previous commands.
    all_frames = []

    for csv_path in sorted(RESULTS_DIR.glob("ablation_*.csv")):
        if csv_path.name == "ablation_all.csv":
            continue

        factor_df = pd.read_csv(csv_path)

        if not factor_df.empty:
            all_frames.append(factor_df)

    if all_frames:
        combined_df = pd.concat(
            all_frames,
            ignore_index=True,
        )

        combined_df = combined_df.drop_duplicates(
            subset=["factor", "level", "algorithm"],
            keep="last",
        )

        combined_df.to_csv(
            RESULTS_DIR / "ablation_all.csv",
            index=False,
            encoding="utf-8-sig",
        )

    print(
        f"\nSaved CSVs and PNGs in {RESULTS_DIR}"
    )


if __name__ == "__main__":
    main()
