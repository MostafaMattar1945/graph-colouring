
import random


def build_neighbour_index(g, vertices):
    position = {v: i for i, v in enumerate(vertices)}
    return [[position[u] for u in g.neighbors(v)] for v in vertices]


def local_search(chromosome, g, vertices, k, max_iter, rng=random,
                 neighbour_index=None):
    """Return an improved COPY of `chromosome` (the input is never changed)."""
    individual = list(chromosome)
    n = len(individual)

    if neighbour_index is None:
        neighbour_index = build_neighbour_index(g, vertices)

    for _ in range(max_iter):
        # 1. Find every vertex that clashes with a neighbour.
        conflicting = [
            i for i in range(n)
            if any(individual[j] == individual[i] for j in neighbour_index[i])
        ]

        # 2. No conflicts left -> stop.
        if not conflicting:
            break

        # 3. Visit them in random order.
        rng.shuffle(conflicting)
        improved = False

        for i in conflicting:
            clashes = [0] * k
            for j in neighbour_index[i]:
                clashes[individual[j]] += 1

            current = clashes[individual[i]]
            best = min(clashes)

            # Move only if strictly better.
            if best < current:
                best_colours = [c for c in range(k) if clashes[c] == best]
                individual[i] = rng.choice(best_colours)
                improved = True

        # 4. Local optimum reached -> stop.
        if not improved:
            break

    return individual