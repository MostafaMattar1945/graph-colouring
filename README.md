# Graph Colouring Problem Solver (AI310 / CS361)

An interactive, high-performance evaluation platform for solving the NP-hard **Graph Colouring Problem (GCP)** using exact search (**Backtracking**) and evolutionary metaheuristics (**Genetic Algorithm** and **Memetic Algorithm**).

---

## 1. Project Status

| Module | Component | Owner | State | Key Files |
|---|---|:---:|:---:|---|
| **M1** | Graph Model, Presets, File Parsers, Bounds | Team Lead / M1 | **Complete** | `src/graph_model.py`, `src/common.py` |
| **M2** | Backtracking Solver (Ordering & Symmetry) | M2 | **Complete** | `src/backtracking.py`, `tests/test_backtracking.py` |
| **M3** | Genetic Algorithm & Genetic Operators | M3 | **Complete** | `src/ga.py`, `src/ga_operators.py` |
| **M4** | Memetic Algorithm & Hill-Climbing Local Search | M4 | **Complete** | `src/ma.py`, `src/local_search.py` |
| **M5** | User Interface & Visualisation Engine | M5 | **Complete** | `app.py`, `docs/`, `tests/test_ui.py` |
| **M6** | Benchmarks, Metrics & Report Integration | M6 | **Complete** | `metrics.py`, `benchmark.py` |

---

## 2. System Architecture

The architecture enforces strict separation of concerns, communicating exclusively through immutable dataclass contracts (`Graph`, `GAParams`, `Result`):

```mermaid
graph TD
    subgraph Input_Layer [Input Layer]
        P[Presets: 6 Benchmarks]
        T[Plain Text Parser]
        C[CSV Parser]
        D[DIMACS .col Parser]
        R[Erdos-Renyi Random G n,p]
    end

    subgraph Core_Model [Graph Model & Bounds - M1]
        G[Graph Class: Adjacency, Conflicts, Validity]
        B[Bounds: Clique Lower Bound & Greedy Upper Bound]
    end

    subgraph Solver_Engine [Algorithmic Solvers]
        M2_BT[M2: Backtracking<br>Exact DFS with Degree Ordering & Pruning]
        M3_GA[M3: Genetic Algorithm<br>Tournament Selection, 1-Pt Crossover, Mutation]
        M4_MA[M4: Memetic Algorithm<br>GA Hybridized with Hill-Climbing Local Search]
    end

    subgraph Contract [Standardized Contract: common.py]
        RES[Result Dataclass:<br>algorithm, success, colouring, k_used, conflicts, time_ms, iterations, backtracks, history, log, timed_out]
    end

    subgraph Presentation [Presentation & Visual Analytics - M5]
        UI[Streamlit Web Dashboard: app.py]
        T1[Tab 1: Graph Visualisation & Red Conflict Edges]
        T2[Tab 2: GA vs MA Convergence Curves]
        T3[Tab 3: Side-by-Side Comparison & CSV Export]
        T4[Tab 4: Execution Trace & Backtracking Log]
        CLI[CLI Sanity Check: run_demo.py]
    end

    Input_Layer --> Core_Model
    Core_Model --> Solver_Engine
    Solver_Engine --> Contract
    Contract --> Presentation
    UI --> T1
    UI --> T2
    UI --> T3
    UI --> T4
```

---

## 3. Project Directory Structure

```text
graph-colouring/
├── app.py                      # [M5] Streamlit interactive UI & visualisation suite
├── benchmark.py                # [M6] Benchmark suites A-D (presets, scalability, DIMACS, convergence)
├── metrics.py                  # [M6] Result verification (honesty checks), multi-seed metrics, DataFrames
├── run_demo.py                 # [M1-M4] CLI demonstration and sanity check script
├── requirements.txt            # Python dependencies (numpy, networkx, matplotlib, pandas, streamlit, pytest)
├── pytest.ini                  # Pytest configuration (pythonpath = .)
├── README.md                   # Project documentation & operational guide
├── .gitignore                  # Git ignore patterns (.venv, __pycache__, etc.)
│
├── src/                        # Core Source Code Package
│   ├── __init__.py             # Package exports
│   ├── common.py               # Shared Interface Contract (Colouring, GAParams, Result, Graph)
│   ├── graph_model.py          # [M1] Undirected Graph, Parsers, Presets, Bounds, GraphError
│   ├── backtracking.py         # [M2] Exact Backtracking solver with degree ordering & pruning
│   ├── ga_operators.py         # [M3] Selection, crossover, mutation, fitness operators
│   ├── ga.py                   # [M3] Genetic Algorithm solver
│   ├── local_search.py         # [M4] Hill-climbing local search operator
│   └── ma.py                   # [M4] Memetic Algorithm solver
│
├── data/                       # Benchmark Graph Datasets
│   ├── complete_k5.col         # DIMACS format: Complete graph K5 (chi = 5)
│   ├── cycle_c5.csv            # CSV format: Cycle graph C5 (chi = 3)
│   └── exam_schedule.txt       # Text format: Course scheduling conflict graph (chi = 3)
│
├── results/                    # Output of `python benchmark.py` (tables and plots for the report)
│   ├── benchmark_presets.csv       # Suite A: BT vs GA vs MA on the 6 presets
│   ├── benchmark_scalability.csv   # Suite B: random graphs G(n, p)
│   ├── benchmark_dimacs.csv        # Suite C: DIMACS .col files
│   ├── plot_presets_k_and_time.png
│   ├── plot_scalability_time.png
│   ├── plot_scalability_k.png
│   └── plot_convergence_ga_vs_ma.png   # Suite D: GA vs MA convergence
│
├── docs/                       # Project Documentation & Study Guides
│   ├── M5_UI_PLAN_AND_HANDOFF.md # [M5] Full UI architecture, viva study guide & 3-min demo script
│   ├── Graph_Colouring_Project_Guide.md # Comprehensive academic project manual
│   ├── Graph Colouring Problem Solver - Team Guide.md # Team execution milestones & contract rules
│   ├── REPORT_CHECKLIST.md     # Instructor requirements -> where each one is covered
│   └── diagrams/               # Report diagrams (PNG) + make_diagrams.py to regenerate them
│
└── tests/                      # Automated Pytest Suite (176 tests passing)
    ├── __init__.py
    ├── test_graph_model.py     # [M1] 12 tests: graph model, parsers, bounds
    ├── test_graph_validation.py# [M1] 18 tests: input validation and edge cases
    ├── test_backtracking.py    # [M2] 49 tests: exact solver, ordering, symmetry, timeouts
    ├── test_ga_operators.py    # [M3] 9 tests: selection, crossover, mutation
    ├── test_ga.py              # [M3] 6 tests: GA execution & convergence
    ├── test_local_search.py    # [M4] 8 tests: hill-climbing conflict repair
    ├── test_ma.py              # [M4] 17 tests: Memetic Algorithm solver
    ├── test_metrics.py         # [M6] 8 tests: result verification and metrics
    ├── test_integration.py     # [M6] 5 tests: end-to-end pipeline and benchmark helpers
    ├── test_solvers_contract.py# [M1-M6] 29 tests: every solver obeys the Result contract
    └── test_ui.py              # [M5] 15 tests: UI helpers and headless Streamlit runs
```

---

## 4. Setup and Installation

### Prerequisites
- Python 3.10+ (tested on Python 3.12)
- Virtual environment recommended

### Installation Steps

```bash
# 1. Clone repository
git clone https://github.com/MostafaMattar1945/graph-colouring.git
cd graph-colouring

# 2. Create and activate virtual environment
python3 -m venv .venv

# Linux / macOS:
source .venv/bin/activate

# Windows (Command Prompt / PowerShell):
# .\.venv\Scripts\Activate.ps1

# 3. Install required packages
pip install -r requirements.txt
```

---

## 5. How to Run

### 5.1 Interactive Web UI (Streamlit)

Launch the visual dashboard with:

```bash
# Make sure your virtual environment is active:
source .venv/bin/activate
streamlit run app.py

# Or directly via venv path:
./.venv/bin/streamlit run app.py
```

The browser will open at `http://localhost:8501`.

#### UI Features & Capabilities:
1. **Graph Input Panel**:
   - **Preset Benchmarks**: Load any of the 6 built-in benchmark graphs with known $\chi(G)$.
   - **Manual Text**: Enter edge pairs (e.g. `A B\nB C` or `A-B, B-C`).
   - **Random Graph $G(n, p)$**: Generate reproducible random graphs with vertex count, edge probability, and seed.
   - **File Upload**: Upload `.txt`, `.csv`, or DIMACS `.col` graph files.
2. **Algorithm Execution**:
   - Run **Backtracking**, **Genetic Algorithm (GA)**, **Memetic Algorithm (MA)** individually, or run **Compare All** to evaluate all three simultaneously.
3. **Hyperparameter Tuning**:
   - Adjust population size, generations, mutation rate, crossover rate, tournament size, elitism, and local search iterations.
4. **Analytical Dashboard Tabs**:
   - **Visualisation**: Renders the coloured graph with fixed layout coordinates. Conflicting edges are highlighted in **dashed crimson lines**. Includes a colour legend and **PNG export**.
   - **Convergence**: Plots conflict reduction curves over generations, directly comparing GA vs MA.
   - **Comparison**: Side-by-side performance table (Colours $k$, conflicts, runtime in ms, steps/generations, backtracks, validity, optimality) with a runtime bar chart and **CSV export**.
   - **Log**: Step-by-step search traces and pruning decisions.

---

### 5.2 CLI Demonstration Script

Run the automated CLI demo to verify parsers, bounds, and solver executions:

```bash
python run_demo.py
```

---

### 5.3 Automated Testing Suite

Run all 176 automated tests across all modules:

```bash
# Run full test suite
pytest

# Run tests quietly with short summary
pytest -q

# Run specific module tests:
pytest tests/test_ui.py            # M5 UI tests (includes headless Streamlit runs)
pytest tests/test_backtracking.py  # M2 Backtracking tests
pytest tests/test_ga.py            # M3 Genetic Algorithm tests
pytest tests/test_ma.py            # M4 Memetic Algorithm tests
pytest tests/test_graph_model.py   # M1 Graph model tests
```

---

## 6. Developer Guidelines & Import Rule

### Standard Import Convention
All code resides inside the `src/` package. Always import from `src`:

```python
from src.common import Graph, Colouring, GAParams, Result
from src.graph_model import load_preset, clique_lower_bound, greedy_upper_bound
from src.backtracking import solve_backtracking
from src.ga import solve_ga
from src.ma import solve_ma
```

### Solver Signature Contract
All solvers adhere to identical input and output signatures:

```python
def solve_backtracking(g: Graph, timeout_s: float = 10.0) -> Result: ...
def solve_ga(g: Graph, params: GAParams) -> Result: ...
def solve_ma(g: Graph, params: GAParams) -> Result: ...
```

---

## 7. Benchmarks and Results

`benchmark.py` runs the comparison of the three algorithms (each one solved separately, then compared on
solution quality and speed) and writes the tables and plots used in the report to `results/`.

```bash
python benchmark.py --quick     # fast smoke run (3 seeds, small budget, 5 s Backtracking timeout)
python benchmark.py             # full run (10 seeds, 10 s Backtracking timeout)
python benchmark.py --seeds 5 --timeout 20   # custom
```

| Suite | What it measures | Output |
|---|---|---|
| A | BT vs GA vs MA on the 6 preset graphs (colours used vs true chi, runtime) | `benchmark_presets.csv`, `plot_presets_k_and_time.png` |
| B | Scalability on random graphs G(n, p): runtime and colours as n grows | `benchmark_scalability.csv`, `plot_scalability_time.png`, `plot_scalability_k.png` |
| C | DIMACS `.col` files placed in `data/` | `benchmark_dimacs.csv` |
| D | Fixed-k convergence of GA vs MA (conflicts per generation, mean +/- std over seeds) | `plot_convergence_ga_vs_ma.png` |

**Result semantics that every consumer of `Result` must respect**

- `Backtracking` is exact: when `timed_out` is `False`, `k_used` **is** the chromatic number.
- If Backtracking hits its time limit it returns `timed_out=True` with a **valid greedy colouring**
  (`success=True`). That `k_used` is only an upper bound, **not** a proven optimum; the UI shows a
  timeout warning and the benchmark never uses such a value as the true chi.
- `GA` / `MA` are heuristics: `success=False` with `colouring=None` means "no valid colouring found",
  which does not prove that none exists.

---

## 8. Tools, Languages and Libraries (for the report)

| Category | Tool |
|---|---|
| Language | Python 3.10+ (tested on 3.12) |
| User interface | Streamlit |
| Graph drawing | NetworkX (layout), Matplotlib (rendering) |
| Data tables / CSV export | pandas, NumPy |
| Testing | pytest (176 automated tests) |
| Version control | Git / GitHub |
| Diagrams | Matplotlib (`docs/diagrams/make_diagrams.py`) |

---

## 9. Report Diagrams

Generated by `python docs/diagrams/make_diagrams.py` (they follow the real code in `src/`):

| File | Content |
|---|---|
| `docs/diagrams/block_diagram_system.png` | System block diagram (input, graph model, solvers, result contract, UI, benchmarks) |
| `docs/diagrams/flowchart_backtracking_overall.png` | Backtracking: k-loop, bounds, timeout fallback |
| `docs/diagrams/flowchart_backtracking_search.png` | Backtracking: recursive search, pruning, symmetry breaking |
| `docs/diagrams/flowchart_genetic.png` | Genetic Algorithm flowchart |
| `docs/diagrams/flowchart_memetic.png` | Memetic Algorithm flowchart (local search highlighted) |
| `docs/diagrams/use_case_diagram.png` | Use-case diagram (user and developer/evaluator) |

The checklist of what the course instructor requires, and where each item is covered, is in
[`docs/REPORT_CHECKLIST.md`](docs/REPORT_CHECKLIST.md).

---

## 10. Documentation & Reference
- **[`docs/M5_UI_PLAN_AND_HANDOFF.md`](docs/M5_UI_PLAN_AND_HANDOFF.md)**: M5 Master Plan, Technical Architecture, 10 Core TA Viva Questions & Answers, and 3-Minute Live Demo Sequence.
- **[`docs/Graph Colouring Problem Solver - Team Guide.md`](docs/Graph%20Colouring%20Problem%20Solver%20-%20Team%20Guide.md)**: Team specifications and role breakdown.
- **[`docs/Graph_Colouring_Project_Guide.md`](docs/Graph_Colouring_Project_Guide.md)**: Theoretical and empirical project manual.
