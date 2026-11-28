import random

from src.graph_model import Graph, load_preset
from src.ga_operators import conflicts_of
from src.local_search import build_neighbour_index, local_search


def create_path_graph():
    # A - B - C
    return Graph.from_edges(["A", "B", "C"], [("A", "B"), ("B", "C")])


def test_build_neighbour_index():
    g = create_path_graph()

    assert build_neighbour_index(g, g.vertices) == [[1], [0, 2], [1]]


def test_local_search_does_not_modify_input():
    g = load_preset("exam_schedule")
    chromosome = [2, 0, 0, 2, 1, 0, 0]
    original = chromosome.copy()

    result = local_search(chromosome, g, g.vertices, k=3, max_iter=20,
                          rng=random.Random(0))

    assert chromosome == original
    assert result is not chromosome


def test_local_search_never_increases_conflicts():
    g = load_preset("exam_schedule")
    chromosome = [2, 0, 0, 2, 1, 0, 0]
    before = conflicts_of(chromosome, g)

    for seed in range(20):
        result = local_search(chromosome, g, g.vertices, k=3, max_iter=20,
                              rng=random.Random(seed))

        assert conflicts_of(result, g) <= before


def test_local_search_fixes_a_simple_conflict():
    # A and B clash. Whatever vertex moves first, it must take colour 1.
    g = Graph.from_edges(["A", "B"], [("A", "B")])

    result = local_search([0, 0], g, g.vertices, k=2, max_iter=5,
                          rng=random.Random(1))

    assert conflicts_of(result, g) == 0


def test_local_search_keeps_valid_chromosome_unchanged():
    g = create_path_graph()
    valid = [0, 1, 0]

    result = local_search(valid, g, g.vertices, k=2, max_iter=10,
                          rng=random.Random(1))

    assert result == valid


def test_local_search_with_zero_iterations_changes_nothing():
    g = create_path_graph()
    chromosome = [0, 0, 0]

    result = local_search(chromosome, g, g.vertices, k=2, max_iter=0,
                          rng=random.Random(1))

    assert result == chromosome


def test_local_search_keeps_colours_in_range():
    g = load_preset("petersen")
    rng = random.Random(5)
    chromosome = [rng.randrange(3) for _ in g.vertices]

    result = local_search(chromosome, g, g.vertices, k=3, max_iter=20,
                          rng=random.Random(5))

    assert len(result) == len(chromosome)
    assert all(0 <= colour < 3 for colour in result)


def test_local_search_is_reproducible_with_same_seed():
    g = load_preset("exam_schedule")
    chromosome = [2, 0, 0, 2, 1, 0, 0]

    result1 = local_search(chromosome, g, g.vertices, 3, 20, random.Random(7))
    result2 = local_search(chromosome, g, g.vertices, 3, 20, random.Random(7))

    assert result1 == result2