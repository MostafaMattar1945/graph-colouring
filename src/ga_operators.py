import random

# ---------------------------------------------------------------------------
# Chromosome = list of ints; gene i is the colour of g.vertices[i].
# ---------------------------------------------------------------------------


def create_individual(n_genes, k, rng=random):
    return [rng.randrange(k) for _ in range(n_genes)]


def create_population(pop_size, n_genes, k, rng=random):
    return [create_individual(n_genes, k, rng) for _ in range(pop_size)]


# ---------------------------------------------------------------------------
# Fitness
# ---------------------------------------------------------------------------
def _edge_index(g):
    """List of (i, j) vertex-position pairs, built once and cached on the graph."""
    n_v, n_e = len(g._adj), len(g._edges)
    cache = getattr(g, "_ga_edge_cache", None)
    if cache is None or cache[0] != n_v or cache[1] != n_e:
        pos = {v: i for i, v in enumerate(g._adj)}
        edges = [(pos[u], pos[v]) for u, v in g._edges]
        cache = (n_v, n_e, edges)
        g._ga_edge_cache = cache
    return cache[2]


def conflicts_of(individual, g):
    """Number of monochromatic edges in the chromosome (same value as
    g.count_conflicts on the equivalent colouring, but much faster)."""
    return sum(1 for i, j in _edge_index(g) if individual[i] == individual[j])


def conflicting_genes(individual, g):
    """Indices of genes that share a colour with at least one neighbour."""
    bad = set()
    for i, j in _edge_index(g):
        if individual[i] == individual[j]:
            bad.add(i)
            bad.add(j)
    return sorted(bad)


def fitness(individual, g):
    """1 / (1 + conflicts): in (0, 1], equal to 1 only for a valid colouring."""
    return 1.0 / (1 + conflicts_of(individual, g))


# ---------------------------------------------------------------------------
# Parent selection
# ---------------------------------------------------------------------------
def tournament_selection(population, fitness_fn, num_parents,
                         tournament_size=3, rng=random):
    parents = []
    for _ in range(num_parents):
        contestants = rng.sample(population, tournament_size)
        winner = contestants[0]
        for individual in contestants[1:]:
            if fitness_fn(individual) > fitness_fn(winner):
                winner = individual
        parents.append(winner)
    return parents


def roulette_wheel_selection(population, fitness_fn, num_parents, rng=random):
    scores = [fitness_fn(ind) for ind in population]
    total = sum(scores)
    if total == 0:
        return [rng.choice(population) for _ in range(num_parents)]
    probabilities = [s / total for s in scores]
    return [
        population[rng.choices(range(len(population)), weights=probabilities, k=1)[0]]
        for _ in range(num_parents)
    ]


def rank_selection(population, fitness_fn, num_parents, rng=random):
    """Linear rank selection: probability depends on rank, not on raw fitness,
    so it keeps selection pressure when all fitness values are close
    (the weakness of roulette with 1/(1+conflicts))."""
    order = sorted(range(len(population)), key=lambda i: fitness_fn(population[i]))
    weights = [0.0] * len(population)
    for rank, idx in enumerate(order, start=1):   # worst -> rank 1, best -> rank N
        weights[idx] = float(rank)
    return [
        population[rng.choices(range(len(population)), weights=weights, k=1)[0]]
        for _ in range(num_parents)
    ]


# ---------------------------------------------------------------------------
# Crossover
# ---------------------------------------------------------------------------
def _check_parents(parent1, parent2):
    if len(parent1) != len(parent2):
        raise ValueError("Both parents must have the same length.")


def one_point_crossover(parent1, parent2, rng=random):
    _check_parents(parent1, parent2)
    if len(parent1) < 2:
        return parent1.copy(), parent2.copy()
    cut = rng.randint(1, len(parent1) - 1)
    return (parent1[:cut] + parent2[cut:], parent2[:cut] + parent1[cut:])


def two_point_crossover(parent1, parent2, rng=random):
    _check_parents(parent1, parent2)
    n = len(parent1)
    if n < 3:
        return one_point_crossover(parent1, parent2, rng)
    a, b = sorted(rng.sample(range(1, n), 2))
    return (parent1[:a] + parent2[a:b] + parent1[b:],
            parent2[:a] + parent1[a:b] + parent2[b:])


def uniform_crossover(parent1, parent2, rng=random):
    _check_parents(parent1, parent2)
    child1, child2 = parent1.copy(), parent2.copy()
    for i in range(len(parent1)):
        if rng.random() < 0.5:
            child1[i], child2[i] = parent2[i], parent1[i]
    return child1, child2


# ---------------------------------------------------------------------------
# Mutation
# ---------------------------------------------------------------------------
def _other_colour(current, k, rng):
    new = rng.randrange(k - 1)
    return new + 1 if new >= current else new


def mutate(individual, k, mutation_rate, rng=random):
    """Random-reset mutation: every gene changes to a different random colour
    with probability mutation_rate."""
    mutated = individual.copy()
    if k == 1:
        return mutated
    for i in range(len(mutated)):
        if rng.random() < mutation_rate:
            mutated[i] = _other_colour(mutated[i], k, rng)
    return mutated


def conflict_directed_mutate(individual, k, mutation_rate, rng=random, g=None):
    """Mutation restricted to genes that are currently in conflict.

    The expected number of mutated genes equals that of random-reset mutation
    (mutation_rate * n), but the changes are spent only on bad genes; a
    conflict-free chromosome is left unchanged."""
    mutated = individual.copy()
    if k == 1 or g is None:
        return mutated
    bad = conflicting_genes(mutated, g)
    if not bad:
        return mutated
    p = min(1.0, mutation_rate * len(mutated) / len(bad))
    for i in bad:
        if rng.random() < p:
            mutated[i] = _other_colour(mutated[i], k, rng)
    return mutated


CROSSOVER_FUNCS = {
    "one_point": one_point_crossover,
    "two_point": two_point_crossover,
    "uniform": uniform_crossover,
}
