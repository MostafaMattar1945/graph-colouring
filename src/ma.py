"""M4 - Memetic Algorithm = the GA engine + local search on every chromosome."""

import random

from src.common import GAParams, Result
from src.ga import evolve, solve_over_k
from src.local_search import build_neighbour_index, local_search


def solve_ma_fixed_k(g, k, params, rng=None, stats=None):
    """Run the Memetic Algorithm with exactly k colours.

    Returns (best_individual, history, generations_used) - same shape as
    solve_ga_fixed_k. The only difference from the GA: the initial population
    and every offspring are improved by hill-climbing (with probability
    params.ls_rate).
    """
    if rng is None:
        rng = random.Random(params.seed)

    vertices = g.vertices
    neighbour_index = build_neighbour_index(g, vertices)

    def improve(individual):
        if rng.random() < params.ls_rate:
            return local_search(individual, g, vertices, k,
                                params.ls_iterations, rng, neighbour_index)
        return individual

    return evolve(g, k, params, rng, improve=improve, stats=stats)


def solve_ma(g, params: GAParams) -> Result:
    return solve_over_k(g, params, "MA", solve_ma_fixed_k)
