import pytest

from src.graph_model import (
    Graph,
    GraphError,
    parse_csv,
    parse_dimacs,
    parse_text,
    random_graph,
)


def test_bidirectional_edge_symmetry():
    g = Graph.from_edges(["A", "B", "C"], [("A", "B"), ("B", "C")])
    adj = g.adj
    assert "B" in adj["A"] and "A" in adj["B"]
    assert "C" in adj["B"] and "B" in adj["C"]
    assert "C" not in adj["A"] and "A" not in adj["C"]


def test_duplicate_edge_deduplication():
    g = Graph()
    g.add_edge("A", "B")
    g.add_edge("A", "B")
    g.add_edge("B", "A")
    assert len(g.edges) == 1
    assert g.degree("A") == 1
    assert g.degree("B") == 1


@pytest.mark.parametrize(
    "loader",
    [
        lambda: Graph.from_edges(["C"], [("C", "C")]),
        lambda: parse_text("C-C"),
        lambda: parse_text("C C"),
        lambda: parse_csv("u,v\nC,C\n"),
        lambda: parse_dimacs("p edge 2 1\ne 1 1\n"),
    ],
)
def test_self_loop_rejection(loader):
    with pytest.raises(GraphError, match="Self-loops"):
        loader()


def test_undefined_vertex_error_handling():
    g = Graph.from_edges(["A", "B"], [("A", "B")])
    with pytest.raises(GraphError, match="not defined"):
        g.degree("Z")
    with pytest.raises(GraphError, match="not defined"):
        g.neighbors("Z")
    with pytest.raises(GraphError, match="not defined"):
        parse_dimacs("p edge 3 1\ne 1 9\n")
    with pytest.raises(GraphError, match="not defined"):
        parse_dimacs("p edge 3 1\ne 0 2\n")


def test_empty_graph_and_empty_parser_inputs():
    empty = Graph()
    assert empty.vertices == []
    assert empty.edges == []
    assert empty.count_conflicts({}) == 0
    assert empty.is_valid({}) is True

    for bad_text in ("", "   \n# comment\n// another comment\n"):
        with pytest.raises(GraphError, match="empty"):
            parse_text(bad_text)

    with pytest.raises(GraphError, match="empty"):
        parse_csv("\n  \n")

    with pytest.raises(GraphError, match="empty"):
        parse_dimacs("c comment only\n")


def test_zero_edge_graph_handling():
    g = Graph.from_edges(["A", "B", "C", "D"], [])
    assert len(g.vertices) == 4
    assert g.edges == []
    assert all(g.degree(v) == 0 for v in g.vertices)
    one_colour = {"A": 0, "B": 0, "C": 0, "D": 0}
    assert g.count_conflicts(one_colour) == 0
    assert g.is_valid(one_colour) is True


@pytest.mark.parametrize(
    "vertices,edges,colouring,expected_conflicts,expected_valid",
    [
        # 1. Valid proper 3-colouring on triangle
        (["A", "B", "C"], [("A", "B"), ("B", "C"), ("A", "C")], {"A": 0, "B": 1, "C": 2}, 0, True),
        # 2. Monochromatic colouring on triangle -> 3 conflicts
        (["A", "B", "C"], [("A", "B"), ("B", "C"), ("A", "C")], {"A": 0, "B": 0, "C": 0}, 3, False),
        # 3. Single conflicting edge in a 4-vertex path
        (["A", "B", "C", "D"], [("A", "B"), ("B", "C"), ("C", "D")], {"A": 0, "B": 0, "C": 1, "D": 0}, 1, False),
        # 4. Incomplete colouring (missing vertex C) -> 0 edge conflicts but invalid
        (["A", "B", "C"], [("A", "B"), ("B", "C")], {"A": 0, "B": 1}, 0, False),
        # 5. Valid 2-colouring on C4
        (["A", "B", "C", "D"], [("A", "B"), ("B", "C"), ("C", "D"), ("D", "A")], {"A": 0, "B": 1, "C": 0, "D": 1}, 0, True),
        # 6. Edgeless graph with all vertices coloured identically -> valid
        (["X", "Y", "Z"], [], {"X": 2, "Y": 2, "Z": 2}, 0, True),
    ],
)
def test_count_conflicts_and_is_valid_cases(
    vertices, edges, colouring, expected_conflicts, expected_valid
):
    g = Graph.from_edges(vertices, edges)
    assert g.count_conflicts(colouring) == expected_conflicts
    assert g.is_valid(colouring) is expected_valid


def test_is_valid_rejects_none_colouring():
    g = Graph.from_edges(["A", "B"], [("A", "B")])
    assert g.is_valid(None) is False


def test_random_graph_seed_determinism():
    g1 = random_graph(15, 0.35, seed=123)
    g2 = random_graph(15, 0.35, seed=123)
    g3 = random_graph(15, 0.35, seed=456)
    assert g1.vertices == g2.vertices
    assert g1.edges == g2.edges
    assert g1.adj == g2.adj
    assert g1.edges != g3.edges
