import pytest

from metrics import verify_result
from src.backtracking import solve_backtracking
from src.common import GAParams, Graph, Result
from src.ga import solve_ga
from src.graph_model import EXPECTED_CHI, list_presets, load_preset, random_graph
from src.ma import solve_ma


SOLVERS = [
    ("Backtracking", solve_backtracking),
    ("GA", solve_ga),
    ("MA", solve_ma),
]


def _run_solver(solver_fn, g: Graph, params: GAParams, timeout_s: float = 10.0) -> Result:
    if solver_fn is solve_backtracking:
        return solver_fn(g, timeout_s=timeout_s)
    return solver_fn(g, params)


@pytest.mark.parametrize("solver_name,solver_fn", SOLVERS)
@pytest.mark.parametrize("preset_name", list_presets())
def test_solver_contract_honesty_and_soundness_on_presets(solver_name, solver_fn, preset_name):
    g = load_preset(preset_name)
    known_chi = EXPECTED_CHI[preset_name]
    params = GAParams(pop_size=40, generations=120, patience=50, seed=42)

    res = _run_solver(solver_fn, g, params, timeout_s=10.0)

    # Contract fields check
    assert isinstance(res, Result)
    assert res.algorithm == solver_name
    assert isinstance(res.success, bool)
    assert isinstance(res.conflicts, int) and res.conflicts >= 0
    assert isinstance(res.time_ms, float) and res.time_ms >= 0.0
    assert isinstance(res.iterations, int) and res.iterations >= 0
    assert isinstance(res.backtracks, int) and res.backtracks >= 0
    assert isinstance(res.history, list)
    assert isinstance(res.log, list)
    assert isinstance(res.timed_out, bool)

    # Independent honesty & soundness verification via M1 helpers
    ver = verify_result(g, res, known_chi=known_chi)
    assert ver["passed"] is True, f"Verification errors: {ver['errors']}"

    if res.success:
        assert res.colouring is not None
        assert g.count_conflicts(res.colouring) == 0
        assert g.is_valid(res.colouring) is True
        assert res.k_used is not None and res.k_used >= known_chi
        assert len(set(res.colouring.values())) >= known_chi

    if solver_fn is solve_backtracking:
        assert res.success is True
        assert res.timed_out is False
        assert res.k_used == known_chi


@pytest.mark.parametrize("solver_name,solver_fn", SOLVERS)
def test_single_vertex_edge_case(solver_name, solver_fn):
    g = Graph.from_edges(["A"], [])
    params = GAParams(pop_size=10, generations=20, seed=7)
    res = _run_solver(solver_fn, g, params)
    ver = verify_result(g, res, known_chi=1)
    assert ver["passed"] is True
    assert res.success is True
    assert res.k_used == 1
    assert res.conflicts == 0
    assert g.is_valid(res.colouring) is True


@pytest.mark.parametrize("solver_name,solver_fn", SOLVERS)
def test_edgeless_multi_vertex_edge_case(solver_name, solver_fn):
    g = Graph.from_edges(["A", "B", "C", "D", "E"], [])
    params = GAParams(pop_size=10, generations=20, seed=7)
    res = _run_solver(solver_fn, g, params)
    ver = verify_result(g, res, known_chi=1)
    assert ver["passed"] is True
    assert res.success is True
    assert res.k_used == 1
    assert res.conflicts == 0
    assert g.is_valid(res.colouring) is True


def test_backtracking_timeout_clean_result():
    hard_g = random_graph(65, 0.5, seed=7)
    res = solve_backtracking(hard_g, timeout_s=0.05)
    assert isinstance(res, Result)
    assert res.timed_out is True
    assert verify_result(hard_g, res)["passed"] is True

    zero_res = solve_backtracking(load_preset("petersen"), timeout_s=0.0)
    assert isinstance(zero_res, Result)
    assert zero_res.timed_out is True
    assert verify_result(load_preset("petersen"), zero_res, known_chi=3)["passed"] is True


@pytest.mark.parametrize("solver_fn", [solve_ga, solve_ma])
@pytest.mark.parametrize("preset_name", ["exam_schedule", "petersen"])
def test_stochastic_solver_seed_determinism(solver_fn, preset_name):
    g = load_preset(preset_name)
    params1 = GAParams(pop_size=30, generations=60, patience=30, seed=42)
    params2 = GAParams(pop_size=30, generations=60, patience=30, seed=42)

    r1 = solver_fn(g, params1)
    r2 = solver_fn(g, params2)

    assert r1.success == r2.success
    assert r1.k_used == r2.k_used
    assert r1.conflicts == r2.conflicts
    assert r1.colouring == r2.colouring
    assert r1.history == r2.history
