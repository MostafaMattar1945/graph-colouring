from __future__ import annotations

import dataclasses
import inspect
import statistics
import time
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

import pandas as pd

from src.common import GAParams, Graph, Result


COMPARISON_COLUMNS: List[str] = [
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

SUMMARY_COLUMNS: List[str] = [
    "Algorithm",
    "Runs",
    "Success Rate (%)",
    "Timed Out",
    "Colours (mean ± std)",
    "Conflicts (mean ± std)",
    "Time ms (mean ± std)",
    "Iterations (mean ± std)",
    "Optimal Rate (%)",
    "Honesty Passed",
    "k_mean",
    "k_std",
    "k_min",
    "k_max",
    "conflicts_mean",
    "conflicts_std",
    "time_ms_mean",
    "time_ms_std",
    "iterations_mean",
    "iterations_std",
    "backtracks_mean",
    "success_rate",
    "optimal_rate",
]


def _is_valid_colour_value(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool) and value >= 0


def verify_result(
    graph: Graph,
    result: Result,
    known_chi: Optional[int] = None,
) -> Dict[str, Any]:
    errors: List[str] = []

    if not isinstance(result, Result):
        return {
            "passed": False,
            "errors": [f"Expected Result instance, got {type(result).__name__}."],
            "reported_success": None,
            "actual_valid": False,
            "reported_conflicts": None,
            "actual_conflicts": None,
            "reported_k": None,
            "actual_k": None,
            "all_vertices_coloured": False,
            "k_consistent": False,
            "chi_consistent": False,
            "is_optimal": None if known_chi is None else False,
        }

    colouring = result.colouring
    graph_vertices = set(graph.vertices)
    actual_valid = False
    actual_conflicts: Optional[int] = None
    actual_k: Optional[int] = None
    all_vertices_coloured = False
    valid_colour_values = False

    if colouring is not None:
        all_vertices_coloured = set(colouring.keys()) == graph_vertices
        valid_colour_values = all(_is_valid_colour_value(c) for c in colouring.values())
        actual_conflicts = graph.count_conflicts(colouring)
        actual_valid = bool(graph.is_valid(colouring) and all_vertices_coloured and valid_colour_values)
        actual_k = len(set(colouring.values()))

        if result.conflicts != actual_conflicts:
            errors.append(
                f"Reported conflicts ({result.conflicts}) != actual conflicts ({actual_conflicts})."
            )
    else:
        if result.conflicts < 0:
            errors.append(f"Reported conflicts ({result.conflicts}) cannot be negative.")

    k_consistent = True
    chi_consistent = True

    if result.success:
        if colouring is None:
            errors.append("result.success is True but result.colouring is None.")
            k_consistent = False
        else:
            if not all_vertices_coloured:
                errors.append("result.success is True but not all graph vertices are coloured.")
            if not valid_colour_values:
                errors.append("result.colouring contains invalid (non-int or negative) colour values.")
            if actual_conflicts != 0 or result.conflicts != 0:
                errors.append(
                    f"result.success is True with conflicts (reported={result.conflicts}, actual={actual_conflicts})."
                )
            if not actual_valid:
                errors.append("result.success is True but graph.is_valid(colouring) is False.")

            if not isinstance(result.k_used, int) or isinstance(result.k_used, bool):
                errors.append(f"result.k_used must be an int when success=True, got {result.k_used!r}.")
                k_consistent = False
            elif len(graph_vertices) == 0:
                if result.k_used != 0 or actual_k != 0:
                    errors.append(
                        f"Empty graph must have k_used=0 and actual_k=0, got k_used={result.k_used}, actual_k={actual_k}."
                    )
                    k_consistent = False
            else:
                # Backtracking sets k_used == actual_k; GA/MA set k_used == tested palette k >= actual_k.
                if result.k_used < 1 or actual_k is None or actual_k > result.k_used:
                    errors.append(
                        f"Inconsistent k_used={result.k_used} for actual distinct colours={actual_k}."
                    )
                    k_consistent = False

            if known_chi is not None and actual_k is not None:
                if isinstance(result.k_used, int) and not isinstance(result.k_used, bool):
                    if result.k_used < known_chi or actual_k < known_chi:
                        errors.append(
                            f"Impossible sub-chromatic colouring: k_used={result.k_used}, "
                            f"actual_k={actual_k} < known_chi={known_chi}."
                        )
                        chi_consistent = False
                elif actual_k < known_chi:
                    errors.append(
                        f"Impossible sub-chromatic colouring: actual_k={actual_k} < known_chi={known_chi}."
                    )
                    chi_consistent = False
    else:
        if result.conflicts < 0:
            errors.append(f"result.conflicts ({result.conflicts}) must be >= 0.")

    if known_chi is None:
        is_optimal: Optional[bool] = None
    else:
        is_optimal = bool(
    result.success
    and actual_valid
    and k_consistent
    and chi_consistent
    and result.k_used == known_chi
)

    return {
        "passed": len(errors) == 0,
        "errors": errors,
        "reported_success": result.success,
        "actual_valid": actual_valid,
        "reported_conflicts": result.conflicts,
        "actual_conflicts": actual_conflicts,
        "reported_k": result.k_used,
        "actual_k": actual_k,
        "all_vertices_coloured": all_vertices_coloured,
        "k_consistent": k_consistent,
        "chi_consistent": chi_consistent,
        "is_optimal": is_optimal,
    }


def _mean_std(values: Sequence[float]) -> Tuple[Optional[float], Optional[float]]:
    if not values:
        return None, None
    if len(values) == 1:
        return float(values[0]), 0.0
    return float(statistics.mean(values)), float(statistics.stdev(values))


def _is_stochastic_solver(solver_fn: Callable[..., Result], params: Optional[GAParams]) -> bool:
    sig_params = inspect.signature(solver_fn).parameters
    if "params" in sig_params:
        return True
    if "timeout_s" in sig_params:
        return False
    return params is not None


def run_with_metrics(
    solver_fn: Callable[..., Result],
    graph: Graph,
    params: Optional[GAParams] = None,
    seeds: Optional[List[int]] = None,
    timeout_s: float = 10.0,
    known_chi: Optional[int] = None,
) -> Dict[str, Any]:
    stochastic = _is_stochastic_solver(solver_fn, params)
    sig_params = inspect.signature(solver_fn).parameters

    raw_results: List[Result] = []
    measured_times_ms: List[float] = []
    verifications: List[Dict[str, Any]] = []

    if stochastic:
        base_params = params if params is not None else GAParams()
        run_seeds: List[Optional[int]] = list(seeds) if seeds else [base_params.seed]
        for s in run_seeds:
            cloned_params = dataclasses.replace(base_params, seed=s)
            t0 = time.perf_counter()
            res = solver_fn(graph, cloned_params)
            elapsed_ms = (time.perf_counter() - t0) * 1000.0
            raw_results.append(res)
            measured_times_ms.append(elapsed_ms)
            verifications.append(verify_result(graph, res, known_chi=known_chi))
    else:
        t0 = time.perf_counter()
        if "timeout_s" in sig_params:
            res = solver_fn(graph, timeout_s=timeout_s)
        else:
            res = solver_fn(graph)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
        raw_results.append(res)
        measured_times_ms.append(elapsed_ms)
        verifications.append(verify_result(graph, res, known_chi=known_chi))

    runs = len(raw_results)
    algorithm = raw_results[0].algorithm if raw_results else getattr(solver_fn, "__name__", "Unknown")

    valid_pairs = [
        (res, ver)
        for res, ver in zip(raw_results, verifications)
        if res.success and ver["actual_valid"] and res.k_used is not None
    ]
    success_count = len(valid_pairs)
    success_rate = success_count / runs if runs > 0 else 0.0
    timed_out_count = sum(1 for res in raw_results if res.timed_out)

    valid_k_values = [float(res.k_used) for res, _ in valid_pairs if res.k_used is not None]
    k_mean, k_std = _mean_std(valid_k_values)
    k_min = int(min(valid_k_values)) if valid_k_values else None
    k_max = int(max(valid_k_values)) if valid_k_values else None

    conflicts_vals = [float(res.conflicts) for res in raw_results]
    conflicts_mean, conflicts_std = _mean_std(conflicts_vals)

    time_ms_mean, time_ms_std = _mean_std(measured_times_ms)

    iterations_vals = [float(res.iterations) for res in raw_results]
    iterations_mean, iterations_std = _mean_std(iterations_vals)

    backtracks_vals = [float(res.backtracks) for res in raw_results]
    backtracks_mean, _ = _mean_std(backtracks_vals)

    if known_chi is None:
        optimal_rate: Optional[float] = None
    else:
        optimal_count = sum(
            1
            for res, ver in valid_pairs
            if res.k_used == known_chi
        )
        optimal_rate = optimal_count / runs if runs > 0 else 0.0

    honesty_passed = all(ver["passed"] for ver in verifications)

    return {
        "algorithm": algorithm,
        "runs": runs,
        "success_count": success_count,
        "success_rate": success_rate,
        "timed_out_count": timed_out_count,
        "k_mean": k_mean,
        "k_std": k_std,
        "k_min": k_min,
        "k_max": k_max,
        "conflicts_mean": conflicts_mean,
        "conflicts_std": conflicts_std,
        "time_ms_mean": time_ms_mean,
        "time_ms_std": time_ms_std,
        "iterations_mean": iterations_mean,
        "iterations_std": iterations_std,
        "backtracks_mean": backtracks_mean,
        "optimal_rate": optimal_rate,
        "honesty_passed": honesty_passed,
        "verifications": verifications,
        "raw_results": raw_results,
    }


def _format_mean_std(mean: Optional[float], std: Optional[float], decimals: int = 2) -> str:
    if mean is None:
        return "N/A"
    std_val = 0.0 if std is None else std
    return f"{mean:.{decimals}f} ± {std_val:.{decimals}f}"


def _optimal_label(algorithm: str, valid: bool, k_used: Optional[int],
                   known_chi: Optional[int], timed_out: bool = False) -> str:
    """Human-readable verdict that shows the reason, not just Yes/No.

    Backtracking can *prove* optimality because it exhausts the search space.
    The GA and the MA are heuristics, so they can only ever match a reference
    chi(G) -- they are never "proved" optimal.
    """
    if timed_out:
        return "Timed out"
    if known_chi is None:
        return "Unknown (χ not known)"
    if not valid:
        return "No valid colouring"
    if k_used is None:
        return "N/A"
    if k_used == known_chi:
        if algorithm == "Backtracking":
            return f"Proved optimal (χ = {known_chi})"
        return f"Optimal (k = χ = {known_chi})"
    return f"Sub-optimal (k = {k_used}, χ = {known_chi})"


def build_comparison_dataframe(
    results: List[Result],
    known_chi: Optional[int] = None,
    graph: Optional[Graph] = None,
) -> pd.DataFrame:
    if not results:
        return pd.DataFrame(columns=COMPARISON_COLUMNS)

    rows: List[Dict[str, Any]] = []
    for r in results:
        if graph is not None:
            ver = verify_result(graph, r, known_chi=known_chi)
            conflicts_val = (
                ver["actual_conflicts"]
                if ver["actual_conflicts"] is not None
                else r.conflicts
            )
            valid = bool(ver["passed"] and ver["actual_valid"] and r.success)
            optimal_str = _optimal_label(
                r.algorithm, valid, r.k_used, known_chi, bool(r.timed_out)
            )
        else:
            conflicts_val = r.conflicts
            valid = bool(r.success and r.conflicts == 0 and r.colouring is not None)
            optimal_str = _optimal_label(
                r.algorithm, valid, r.k_used, known_chi, bool(r.timed_out)
            )

        rows.append(
            {
                "Algorithm": r.algorithm,
                "Colours (k)": r.k_used if r.k_used is not None else "N/A",
                "Conflicts": conflicts_val,
                "Time (ms)": round(float(r.time_ms), 2),
                "Iterations": r.iterations,
                "Backtracks": r.backtracks if r.algorithm == "Backtracking" else "N/A",
                "Valid": valid,
                "Timed Out": bool(r.timed_out),
                "Optimal?": optimal_str,
            }
        )

    return pd.DataFrame(rows, columns=COMPARISON_COLUMNS)


def build_summary_dataframe(metric_dicts: List[Dict[str, Any]]) -> pd.DataFrame:
    if not metric_dicts:
        return pd.DataFrame(columns=SUMMARY_COLUMNS)

    rows: List[Dict[str, Any]] = []
    for m in metric_dicts:
        opt_rate = m.get("optimal_rate")
        rows.append(
            {
                "Algorithm": m["algorithm"],
                "Runs": m["runs"],
                "Success Rate (%)": round(float(m["success_rate"]) * 100.0, 1),
                "Timed Out": m["timed_out_count"],
                "Colours (mean ± std)": _format_mean_std(m.get("k_mean"), m.get("k_std")),
                "Conflicts (mean ± std)": _format_mean_std(
                    m.get("conflicts_mean"), m.get("conflicts_std")
                ),
                "Time ms (mean ± std)": _format_mean_std(
                    m.get("time_ms_mean"), m.get("time_ms_std")
                ),
                "Iterations (mean ± std)": _format_mean_std(
                    m.get("iterations_mean"), m.get("iterations_std"), decimals=1
                ),
                "Optimal Rate (%)": (
                    round(float(opt_rate) * 100.0, 1) if opt_rate is not None else "N/A"
                ),
                "Honesty Passed": bool(m["honesty_passed"]),
                "k_mean": m.get("k_mean"),
                "k_std": m.get("k_std"),
                "k_min": m.get("k_min"),
                "k_max": m.get("k_max"),
                "conflicts_mean": m.get("conflicts_mean"),
                "conflicts_std": m.get("conflicts_std"),
                "time_ms_mean": m.get("time_ms_mean"),
                "time_ms_std": m.get("time_ms_std"),
                "iterations_mean": m.get("iterations_mean"),
                "iterations_std": m.get("iterations_std"),
                "backtracks_mean": m.get("backtracks_mean"),
                "success_rate": m.get("success_rate"),
                "optimal_rate": opt_rate,
            }
        )

    return pd.DataFrame(rows, columns=SUMMARY_COLUMNS)


def aggregate_convergence_histories(
    results: Sequence[Result],
    target_length: Optional[int] = None,
) -> Tuple[List[int], List[float], List[float]]:
    histories = [list(r.history) for r in results if r.history]
    if not histories:
        return [], [], []

    max_len = max(max(len(h) for h in histories), target_length or 0)
    padded = [h + [h[-1]] * (max_len - len(h)) for h in histories]

    generations = list(range(max_len))
    means: List[float] = []
    stds: List[float] = []

    for gen_idx in generations:
        col = [float(h[gen_idx]) for h in padded]
        mean_val, std_val = _mean_std(col)
        means.append(0.0 if mean_val is None else mean_val)
        stds.append(0.0 if std_val is None else std_val)

    return generations, means, stds
