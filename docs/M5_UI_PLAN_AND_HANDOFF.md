# M5: User Interface and Visualisation — Architecture and Defense Reference

> **Course**: AI310 / CS361 — Artificial Intelligence  
> **Project**: Graph Colouring Problem Solver (Backtracking, Genetic Algorithm, Memetic Algorithm)  
> **Role**: Module 5 (M5) — UI & Visualisation Lead  
> **Primary File**: [`app.py`](file:///home/mattar/projects/graph-colouring/app.py)  
> **Author**: M5 Lead  
> **Version**: 2.1 (Production Interface & Viva Defense Reference)

---

## 1. Executive Summary

As the **M5 (UI & Visualisation) Lead**, this module implements the graphical interface connecting all algorithmic components of the project:
- **M1**: [`src/graph_model.py`](file:///home/mattar/projects/graph-colouring/src/graph_model.py) and [`src/common.py`](file:///home/mattar/projects/graph-colouring/src/common.py) (Graph data structure, Bounds, Presets, Parsers)
- **M2**: [`src/backtracking.py`](file:///home/mattar/projects/graph-colouring/src/backtracking.py) (Exact Backtracking with Degree Ordering & Symmetry Breaking)
- **M3**: [`src/ga.py`](file:///home/mattar/projects/graph-colouring/src/ga.py) and [`src/ga_operators.py`](file:///home/mattar/projects/graph-colouring/src/ga_operators.py) (Genetic Algorithm & Genetic Operators)
- **M4**: [`src/ma.py`](file:///home/mattar/projects/graph-colouring/src/ma.py) and [`src/local_search.py`](file:///home/mattar/projects/graph-colouring/src/local_search.py) (Memetic Algorithm & Hill-Climbing Local Search)
- **M5**: [`app.py`](file:///home/mattar/projects/graph-colouring/app.py) and [`tests/test_ui.py`](file:///home/mattar/projects/graph-colouring/tests/test_ui.py) (Streamlit User Interface & Visualisations)

This document provides:
1. **Technical Architecture**: Data flow, component breakdown, and layout caching.
2. **Viva Defense Reference**: Exact answers to algorithmic and implementation questions for the live demonstration.

---

## 2. System Architecture & Inter-Module Contracts

### 2.1 Execution Pipeline

```mermaid
graph TD
    User([User / Evaluator]) -->|Input Graph & Parameters| UI[M5: Streamlit Interface <br> app.py]
    UI -->|Parses & Validates Input| M1[M1: Graph Model & Bounds <br> src/graph_model.py]
    M1 -->|Returns Graph, Bounds, Presets| UI
    
    UI -->|g, timeout_s| M2[M2: Backtracking <br> src/backtracking.py]
    UI -->|g, GAParams| M3[M3: Genetic Algorithm <br> src/ga.py]
    UI -->|g, GAParams| M4[M4: Memetic Algorithm <br> src/ma.py]
    
    M2 -->|Result: log, steps, backtracks| UI
    M3 -->|Result: history, generations| UI
    M4 -->|Result: history, generations| UI
    
    UI -->|Tab 1: Visualisation| V1[NetworkX Coloured Graph & Conflict Edges]
    UI -->|Tab 2: Convergence| V2[Matplotlib GA vs MA Conflict Curves]
    UI -->|Tab 3: Comparison| V3[Performance DataFrame & Bar Chart & CSV Export]
    UI -->|Tab 4: Log| V4[Execution Log & Search Traces]
```

### 2.2 Data Contract (`src/common.py`)

```python
Colouring = Dict[str, int]  # Vertex name -> integer colour index (0 .. k-1)

@dataclass
class GAParams:
    pop_size: int = 50
    generations: int = 200
    crossover_rate: float = 0.8
    mutation_rate: float = 0.05      # Per-gene probability
    elite_count: int = 2
    selection: str = "tournament"    # "tournament" | "roulette"
    tournament_size: int = 3
    patience: int = 50               # Early stop if stale generations
    seed: Optional[int] = None
    ls_iterations: int = 20          # MA only: hill-climbing passes
    ls_rate: float = 1.0             # MA only: fraction of offspring improved

@dataclass
class Result:
    algorithm: str                   # "Backtracking" | "GA" | "MA"
    success: bool                    # True if valid colouring found
    colouring: Optional[Colouring]   # None if failed
    k_used: Optional[int]            # Number of colours in solution
    conflicts: int                   # 0 if valid colouring
    time_ms: float                   # Execution runtime in milliseconds
    iterations: int                  # BT: search steps | GA/MA: generations
    backtracks: int = 0              # BT only: recursive backtracks
    history: List[int] = field(default_factory=list)  # Best conflicts per gen
    log: List[str] = field(default_factory=list)      # Step-by-step trace
    timed_out: bool = False
```

---

## 3. UI Component Structure

### 3.1 Sidebar (Inputs & Controls)
1. **Graph Input**:
   - **Preset Benchmark**: Loads one of 6 built-in benchmarks (`exam_schedule`, `petersen`, `cycle_c5`, `complete_k5`, `bipartite_k33`, `grotzsch`) using M1's `load_preset()`.
   - **Manual Text**: Free-form input parsed by M1's `parse_text()`. Catches self-loops (`C-C`) and malformed lines via `GraphError`.
   - **Random Generator $G(n, p)$**: Generates Erdős–Rényi random graphs via M1's `random_graph()`.
   - **Upload File**: Supports `.txt`, `.csv`, and DIMACS `.col` standard format.
2. **Algorithm Selector**:
   - `Backtracking`, `Genetic Algorithm (GA)`, `Memetic Algorithm (MA)`, `Compare All`.
   - Displays warning when $|V| > 15$ for Backtracking due to $O(k^n)$ worst-case complexity.
3. **Hyperparameters**:
   - Backtracking timeout ($1 \dots 30$s).
   - GA/MA parameters: population size, generations, crossover rate, mutation rate, selection method, tournament size, elitism, patience, seed.
   - MA-specific parameters: local search iterations, local search rate.

### 3.2 Main Dashboard Tabs
1. **Visualisation**:
   - Renders colour-coded network graph using NetworkX and Matplotlib.
   - Caches node layout in `st.session_state` with fixed seed to avoid jitter.
   - Highlights monochromatic conflict edges with dashed crimson lines (`#D9534F`).
   - Categorized colour assignment breakdown.
   - PNG export button.
2. **Convergence**:
   - Plots conflict reduction curves across generations.
   - Displays both GA and MA curves simultaneously when "Compare All" is executed.
3. **Comparison**:
   - Side-by-side performance table (`Colours (k)`, `Conflicts`, `Time (ms)`, `Steps / Gens`, `Backtracks`, `Valid`, `Optimal`).
   - Execution time bar chart.
   - CSV export button (`solver_comparison.csv`).
4. **Log**:
   - Formatted execution trace displaying step-by-step search and pruning decisions for Backtracking, and generation summaries for GA/MA.

---

## 4. Viva Defense & Technical Questions

### Q1: What is the chromatic number $\chi(G)$ and why is Graph Colouring NP-Hard?
- **Answer**: $\chi(G)$ is the minimum number of colours required to colour all vertices such that no two adjacent vertices share the same colour. Deciding if an arbitrary graph is $k$-colourable (for $k \ge 3$) is one of Karp's 21 NP-complete problems. The search space grows exponentially ($k^n$), so no polynomial-time algorithm guarantees optimal solutions for general graphs.

### Q2: How does Backtracking prune the search space?
- **Answer**: 
  1. **Constraint Pruning**: The search checks `is_safe(v, c)` before assigning colour $c$. If an adjacent vertex already has colour $c$, the branch is immediately pruned.
  2. **Degree Ordering (`order_vertices`)**: Vertices are sorted in descending order of degree. Highly connected vertices have the most constraints and are assigned first, triggering pruning near the top of the search tree.
  3. **Symmetry Breaking**: For the first vertex, only colour 0 is tested, eliminating redundant isomorphic colour permutations.

### Q3: How is a chromosome encoded in GA and MA?
- **Answer**: Direct integer-vector encoding of length $n = |V|$. Gene $i$ stores an integer colour index $c \in \{0, 1, \dots, k-1\}$ assigned to vertex $v_i$.

### Q4: Why is fitness formulated as $f = \frac{1}{1 + \text{conflicts}}$?
- **Answer**: Graph colouring minimizes conflicts, whereas evolutionary selection maximizes fitness. The function $f = \frac{1}{1 + \text{conflicts}}$ maps conflicts $\in [0, \infty)$ monotonically into fitness $\in (0, 1]$. When conflicts = 0, fitness reaches 1.0. The denominator term $+1$ avoids division by zero.

### Q5: How does Memetic Algorithm (MA) differ from Genetic Algorithm (GA)?
- **Answer**: Pure GA relies strictly on randomized crossover and mutation. MA incorporates a **hill-climbing local search** (`local_search.py`) applied to offspring. For each conflicting vertex, the local search iterates through all $k$ available colours and greedily reassigns the vertex to the colour that minimizes conflicts with its neighbors.

### Q6: How is graph layout determinism maintained in Streamlit?
- **Answer**: Streamlit reruns the script upon any widget interaction. Calling `nx.spring_layout` without state preservation would regenerate coordinates, causing vertices to jump or rotate. In `app.py`, node positions are generated once with a fixed seed (`seed=42`) and cached in `st.session_state["layout_pos"]`. Positions are only recalculated when the graph structure changes.

### Q7: How does the UI handle invalid or conflicting solutions?
- **Answer**: In `render_graph_figure`, all edges $(u, v) \in E$ are evaluated. Edges connecting vertices with the same colour are classified as conflicts and rendered with a distinct dashed crimson stroke (`#D9534F`, width 3.0). Normal edges are rendered in muted gray. Status alerts indicate whether the colouring is strictly valid (0 conflicts) or invalid.

---

## 5. Live Demonstration Sequence (3 Minutes)

1. **Step 1 (0:00 - 0:40) — Preset & Theoretical Bounds**:
   - Select preset `Exam Scheduling (7 courses) [χ=3]`.
   - Point out theoretical bounds calculated by M1 ($3 \le \chi \le 5$).
2. **Step 2 (0:40 - 1:20) — Exact Backtracking & Trace**:
   - Run `Backtracking`.
   - Show Tab 1: valid 3-colouring with 0 conflicts in $< 1$ ms.
   - Show Tab 4: exact search trace displaying degree-ordered assignments and branch pruning.
3. **Step 3 (1:20 - 2:10) — Comparative Evolutionary Analysis**:
   - Select `Compare All` and click `Run Solver`.
   - Open Tab 2 (Convergence): demonstrate how MA converges to 0 conflicts in fewer generations than GA due to hill-climbing local search.
   - Open Tab 3 (Comparison): review the side-by-side performance table and runtime bar chart.
4. **Step 4 (2:10 - 2:40) — Visualisation & Export**:
   - Switch back to Tab 1: toggle between Backtracking, GA, and MA colourings.
   - Demonstrate PNG and CSV exports.
5. **Step 5 (2:40 - 3:00) — Validation Handling**:
   - Switch to Manual Text, input self-loop `A-A`, and show the clear `GraphError` alert preventing invalid runs.

---
*Created for M5 Lead — Graph Colouring Problem Solver Team Project.*
