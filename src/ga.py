
"""M3 - Genetic Algorithm for graph colouring (also the engine used by the MA)."""

import random
import time

from src.common import CROSSOVERS, MUTATIONS, SELECTIONS, SURVIVORS, GAParams, Result
from src.graph_model import clique_lower_bound, greedy_upper_bound
from src.ga_operators import (
    CROSSOVER_FUNCS,
    conflict_directed_mutate,
    conflicts_of,
    create_population,
    mutate,
    rank_selection,
    roulette_wheel_selection,
    tournament_selection,
)
from src.local_search import build_neighbour_index  # noqa: F401 (re-export for callers)


def validate_params(params: GAParams) -> None:
    # Population and generation settings
    if params.pop_size < 1:
        raise ValueError("pop_size must be at least 1.")

    if params.generations < 1:
        raise ValueError("generations must be at least 1.")

    # Probability values must be between 0 and 1
    for name, value in (
        ("crossover_rate", params.crossover_rate),
        ("mutation_rate", params.mutation_rate),
        ("ls_rate", params.ls_rate),
    ):
        if not 0 <= value <= 1:
            raise ValueError(f"{name} must be between 0 and 1.")

    # Other numeric settings
    if params.tournament_size < 1:
        raise ValueError("tournament_size must be at least 1.")

    if not 0 <= params.elite_count <= params.pop_size:
        raise ValueError("elite_count must be between 0 and pop_size.")

    if params.patience < 0:
        raise ValueError("patience cannot be negative.")

    if params.ls_iterations < 0:
        raise ValueError("ls_iterations cannot be negative.")

    # Validate algorithm choices
    for name, value, allowed in (
        ("selection", params.selection, SELECTIONS),
        ("crossover", params.crossover, CROSSOVERS),
        ("mutation", params.mutation, MUTATIONS),
        ("survivor", params.survivor, SURVIVORS),
    ):
        if value not in allowed:
            raise ValueError(
                f"{name} must be one of {allowed}, got {value!r}."
            )


def evolve(g, k, params, rng=None, improve=None, stats=None):
    """Generic evolutionary loop with exactly k colours.

    improve: optional function chromosome -> chromosome applied to the initial
    population and to every offspring (this is what turns the GA into the MA).
    stats: optional dict; "avg_history" (mean conflicts per generation) is
    stored in it.

    Returns (best_individual, history, generations_used); history[i] is the
    best number of conflicts seen up to generation i.
    """
    validate_params(params)
    if rng is None:
        rng = random.Random(params.seed)

    vertices = g.vertices
    n = len(vertices)
    pop_size = params.pop_size
    elite_count = max(0, min(params.elite_count, pop_size))
    crossover_fn = CROSSOVER_FUNCS[params.crossover]

    if params.mutation == "conflict":
        def mutation_fn(ind):
            return conflict_directed_mutate(
                ind, k, params.mutation_rate, rng, g
            )
    else:
        def mutation_fn(ind):
            return mutate(ind, k, params.mutation_rate, rng)

    def improve_fn(ind):
        return improve(ind) if improve is not None else ind

    population = [
        improve_fn(ind)
        for ind in create_population(pop_size, n, k, rng)
    ]

    def evaluate(pop):
        """Sort pop best-first; return {id(individual): conflicts}."""
        conf = {id(ind): conflicts_of(ind, g) for ind in pop}
        pop.sort(key=lambda ind: conf[id(ind)])
        return conf

    def select_parents(pop, conf):
        def fitness_fn(ind):
            return 1.0 / (1 + conf[id(ind)])

        if params.selection == "tournament":
            return tournament_selection(
                pop,
                fitness_fn,
                2,
                tournament_size=min(params.tournament_size, len(pop)),
                rng=rng,
            )

        if params.selection == "roulette":
            return roulette_wheel_selection(pop, fitness_fn, 2, rng)

        return rank_selection(pop, fitness_fn, 2, rng)

    history, avg_history = [], []
    best_conflicts = float("inf")
    best_individual = None
    stale = 0
    generations_used = 0
    plus = params.survivor == "mu_plus_lambda"

    for _ in range(params.generations):
        generations_used += 1

        conf = evaluate(population)
        current_best = population[0]
        current_conflicts = conf[id(current_best)]

        if current_conflicts < best_conflicts:
            best_conflicts = current_conflicts
            best_individual = current_best.copy()
            stale = 0
        else:
            stale += 1

        history.append(best_conflicts)
        avg_history.append(sum(conf.values()) / len(conf))

        if best_conflicts == 0:
            break

        if params.patience > 0 and stale >= params.patience:
            break

        if generations_used >= params.generations:
            break

        # Generational: keep elites, fill the rest with offspring.
        # mu+lambda: no elites; breed pop_size children, then keep the best
        # pop_size of parents + children.
        children = [] if plus else [
            ind.copy() for ind in population[:elite_count]
        ]

        while len(children) < pop_size:
            parent1, parent2 = select_parents(population, conf)

            if rng.random() < params.crossover_rate:
                child1, child2 = crossover_fn(parent1, parent2, rng)
            else:
                child1, child2 = parent1.copy(), parent2.copy()

            children.append(improve_fn(mutation_fn(child1)))

            if len(children) < pop_size:
                children.append(improve_fn(mutation_fn(child2)))

        if plus:
            pool = population + children
            evaluate(pool)
            population = pool[:pop_size]
        else:
            population = children

    if stats is not None:
        stats["avg_history"] = avg_history

    return best_individual, history, generations_used


def solve_ga_fixed_k(g, k, params, rng=None, stats=None):
    """Plain GA with exactly k colours."""
    return evolve(g, k, params, rng, improve=None, stats=stats)


def solve_over_k(g, params, name, fixed_k_fn):
    """Try k = lower bound .. upper bound and return the first k the heuristic
    can solve. Shared by the GA and the MA."""
    start = time.perf_counter()

    def elapsed():
        return (time.perf_counter() - start) * 1000

    if len(g.vertices) == 0:
        return Result(
            algorithm=name,
            success=True,
            colouring={},
            k_used=0,
            conflicts=0,
            time_ms=elapsed(),
            iterations=0,
            history=[],
            log=["Empty graph: no colouring required."],
        )

    validate_params(params)
    lower = max(1, clique_lower_bound(g))
    upper = max(lower, greedy_upper_bound(g))
    rng = random.Random(params.seed)

    log = [f"Bounds: lower={lower}, upper={upper}."]
    total_generations = 0
    best = None  # (conflicts, k, individual, history, avg_history)

    for k in range(lower, upper + 1):
        stats = {}
        individual, history, gens = fixed_k_fn(
            g, k, params, rng, stats=stats
        )
        total_generations += gens
        conflicts = conflicts_of(individual, g)

        log.append(
            f"k={k}: best conflicts={conflicts} after {gens} generation(s)."
        )

        if best is None or conflicts < best[0]:
            best = (
                conflicts,
                k,
                individual,
                history,
                stats.get("avg_history", []),
            )

        if conflicts == 0:
            colouring = dict(zip(g.vertices, individual))

            if g.is_valid(colouring):
                log.append(f"Valid colouring found using k={k}.")
                return Result(
                    algorithm=name,
                    success=True,
                    colouring=colouring,
                    k_used=k,
                    conflicts=0,
                    time_ms=elapsed(),
                    iterations=total_generations,
                    history=history,
                    log=log,
                    avg_history=stats.get("avg_history", []),
                )

    conflicts, k, individual, history, avg_history = best

    log.append(
        f"No valid colouring found. {name} is heuristic, so this does not prove "
        "that no solution exists. Showing the best attempt (it has conflicts)."
    )

    colouring = dict(zip(g.vertices, individual))

    return Result(
        algorithm=name,
        success=False,
        colouring=colouring,
        k_used=k,
        conflicts=g.count_conflicts(colouring),
        time_ms=elapsed(),
        iterations=total_generations,
        history=history,
        log=log,
        avg_history=avg_history,
    )


def solve_ga(g, params: GAParams) -> Result:
    return solve_over_k(g, params, "GA", solve_ga_fixed_k)
