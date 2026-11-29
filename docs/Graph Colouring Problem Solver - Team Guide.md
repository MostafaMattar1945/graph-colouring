AI310 / CS361 ARTIFICIAL INTELLIGENCE • FALL 2026 

# Graph Colouring Problem Solver — Team Guide 

Backtracking • Genetic Algorithm • Memetic Algorithm 

6-Member Team Guide: Concept & Requirements • Fair Task Distribution • Complete Application Simulation 

How to read this guide: All team members must read Part 1 and Part 3 completely, as you will be questioned on the entire system during the final discussion. For Part 2, study your own member card in detail and skim the remaining cards to understand team dependencies and deliverables. All simulation numbers in Part 3 come from running an actual reference implementation. 

## Part 1: Project Overview & Team Requirements 

### 1.1 The Core Idea Simply Explained 

You are given a graph: a set of points called vertices and lines connecting them called edges. The objective is to assign a colour to every vertex so that no two connected vertices share the same colour, using the minimum possible number of colours. This minimum number is called the Chromatic Number, denoted as χ(G). 

Real-Life Example (Used in our Simulation): In University Exam Scheduling, each course is a vertex. If at least one student is enrolled in two courses, an edge connects them (their exams cannot be scheduled simultaneously). Each colour represents an exam time slot, and the minimum number of colours equals the minimum exam slots required. Other real-world applications include radio frequency assignment for cell towers, map colouring, and register allocation in compilers. 

|Term|Definition & Practical Meaning|
|---|---|
|Valid colouring|Every vertex has an assigned colour, and no edge connects two vertices of the<br>same colour.|
|Conflict|An edge whose two endpoints have the same colour (a constraint violation).<br>Having<br>conflicts = 0means the colouring is valid.|
|k-colouring|A vertex colouring that uses at mostkcolours (numbered<br>0…k−1 ).|
|Chromatic numberχ(G)|The smallest integerkfor which a validk-colouring exists.|
|Degree|The number of edges connected to a vertex. IfΔis the maximum degree in the<br>graph, thenχ≤Δ+ 1.|
|Lower bound|A triangle (3 mutually connected vertices) requiresχ≥ 3. Any fully connected<br>subgraph (clique) of sizemguaranteesχ≥ m.|



Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 1 of 15 

Why is this problem hard? The Graph Colouring Problem is NP-hard: there is no known polynomial-time algorithm guaranteed to find the optimal solution for all large graphs. Therefore, this project implements and compares three complementary approaches: one exact solver (Backtracking) and two evolutionary metaheuristics (Genetic Algorithm and Memetic Algorithm). 

### 1.2 Project Goals & Mandatory Requirements 

The project requires applying core AI search and evolutionary algorithms to build a complete Python application, experimental evaluation, technical documentation, and live team demonstration in Week 12/13. 

|#|Requirement|Practical Implementation|Owners|
|---|---|---|---|
|1|User-Defined Graphs|Manual input of vertices and edges, plus random graph<br>generator, built-in presets, and file upload (<br>.txt ,<br>.csv ,<br>.col ) with clear validation errors.|M1, M5|
|2|Backtracking|Sequential vertex colouring that backtracks upon conflict;<br>returns an optimal valid colouring or mathematically proves a<br>givenkis impossible.|M2|
|3|GA & MA|Evolves a population of candidate colourings across<br>generations (selection, crossover, mutation). MA adds local<br>search (hill-climbing) to offspring.|M3, M4|
|4|User Interface|Interactive interface to load graphs, choose algorithms, adjust<br>hyperparameters, and execute runs.|M5|
|5|Solution Visualisation|Renders the coloured graph, conflict convergence curves, and<br>side-by-side comparison tables.|M5|
|6|Performance Metrics|Measures colours found (χ), execution time (ms),<br>iterations/steps/backtracks, and remaining conflicts.|M6|
|7|Parameter Tuning|Allows users to tune population size, mutation rate, etc.,<br>backed by multi-seed experimental studies in the report.|M4, M5, M6|



### 1.3 How the Three Algorithms Work 

A) Backtracking Search (Exact Method) 

Mechanism: Colours vertices one by one. For each vertex, it tries colours 0 … k−1 . If a colour is unused by any already-coloured neighbour, it assigns the colour and recurses to the next vertex. If no colour is valid, it backtracks to the previous vertex and tries its next available colour. Pruning immediately abandons any branch the instant a conflict occurs. 

Trade-offs: 100% exact—if it reports that k colours are impossible, it is proven, guaranteeing the true χ(G). However, its worst-case complexity is O(k<sup>n</sup> ), making it slow on large, dense graphs. Key optimisations include ordering vertices by highest degree first, symmetry breaking, starting k at the lower bound, and enforcing a timeout. 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 2 of 15 

#### B) Genetic Algorithm (GA — Evolutionary Search) 

Mechanism: Represents each candidate colouring as a chromosome—a list of length n where each gene is a vertex's colour (e.g., [2, 0, 0, 2, 1, 0, 0] for 7 vertices with k = 3). Fitness is defined as 1 / (1 + conflicts), so conflicts = 0 yields fitness = 1.0 . Each generation applies tournament or roulette selection, one-point crossover, random per-gene mutation, and elitism (copying the top 1–2 solutions unchanged). Evolution stops when conflicts = 0 , max generations are reached, or no improvement occurs for patience generations. 

Trade-offs: Fast and scalable to large graphs, but provides no optimality guarantee and can suffer from premature convergence or require more than χ colours. 

C) Memetic Algorithm (MA = GA + Local Search) 

Mechanism: Follows the exact same evolutionary loop as GA, except every new offspring undergoes hill-climbing local search before entering the next generation. For each conflicting vertex, local search tests all k colours and moves the vertex to the colour with the fewest neighbour conflicts, repeating until a local optimum or ls_iterations is reached. 

Synergy: GA provides global exploration across the search space, while hill-climbing provides local exploitation to repair flawed solutions and escape local maxima. To ensure a fair scientific comparison, MA imports GA's operators directly rather than rewriting them. 

GA Loop:  Initial Population → Fitness → Selection → Crossover → Mutation → Elitism & Next Gen 

MA Loop:  Initial Population → Fitness → Selection → Crossover → Mutation → [HillClimbing] → Elitism & Next Gen 

#### D) Combined System Role & Finding χ(G) 

|Algorithm|Role in Project|Key Outputs|
|---|---|---|
|Backtracking|Ground Truth:Computes exactχon small/medium<br>graphs to validate unit tests and benchmark GA/MA.|Optimal colouring + step &<br>backtrack counts|
|GA|Baseline Heuristic:Fast evolutionary solver for<br>larger graphs without optimality guarantees.|Valid colouring + conflict<br>convergence history|
|MA|Improved Heuristic:Hybridizes GA with local<br>search for higher solution quality at higher per-<br>generation cost.|Higher-quality colouring +<br>convergence history|



How GA and MA find the Chromatic Number (χ): Because GA and MA only test whether a valid colouring exists for a fixed k (seeking conflicts = 0 ), the outer solver loops k upward from the lower bound until a conflict-free solution is found: 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 3 of 15 

for k in range(lower_bound, upper_bound + 1):   # e.g., 3 up to Δ + 1 

best = run_evolution(graph, k)              # Run GA or MA with genes in 0..k1 if best.conflicts == 0: 

return k, best                          # First valid k is our χ estimate return fallback(greedy_colouring)               # Fallback if budget exhausted 

### 1.4 Required Knowledge, Tools & Engineering Rules 

Core Knowledge: Python data structures ( dict , list , set , dataclass , type hints, random.seed , time.perf_counter ), undirected graph representations (adjacency lists, vertex degrees), recursion with pruning, evolutionary operators, premature convergence, hill-climbing, and multi-seed statistical benchmarking. 

Required Toolchain: Python 3.10+, networkx and matplotlib (graph and chart rendering), Streamlit (recommended UI framework—finalize on Day 1), pandas (tables and CSV export), pytest (unit/integration testing), and Git + GitHub (feature branches and Pull Requests). 

pip install networkx matplotlib pandas streamlit pytest streamlit run app.py 

Implementation & Integrity Rules: Unlike single-direction edge examples, our undirected 

Graph.add_edge(u, v) must add edges in both directions and reject self-loops (e.g., C-C ). AI tools may be used for learning, but every student must write their own module and be able to explain every line during the discussion. 

### 1.5 System Workflow & Folder Architecture 

Execution Pipeline: (1) User supplies vertices/edges via text, preset, random generator, or file upload → (2) Input is validated and converted into an undirected Graph object → (3) User selects Backtracking, GA, MA, or Compare All with parameters → (4) Solver executes and returns a standardized Result object → (5) UI renders the coloured graph, convergence curves, comparison table, and execution log. 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 4 of 15 

|gra|ph-colouring-solver/|||
|---|---|---|---|
|├──|app.py|# [M5]|Streamlit user interface & visualisations|
|├── <br>(tx|graph_model.py<br>t/csv/DIMACS)|# [M1]|Graph class, bounds, random generators, parsers|
|├── <br>hel|common.py<br>pers|# [M1]|Shared Result & GAParams dataclasses, validation|
|├── <br>bre|backtracking.py<br>aking|# [M2]|Exact backtracking solver with ordering & symmetry|
|├── <br>MA)|ga_operators.py|# [M3]|Selection, crossover, mutation (shared by GA and|
|├──|ga.py|# [M3]|Genetic Algorithm solver|
|├── <br>├──|local_search.py<br>ma.py|# [M4]<br># [M4]|Hill-climbing local search operator<br>Memetic Algorithm solver|
|├── <br>bui|metrics.py<br>lder|# [M6]|Timing, multi-seed statistics, comparison DataFrame|
|├──|benchmark.py|# [M6]|Automated benchmark runner -> results/*.csv & plots|
|├──|tests/|# [M6]|Integration & unit test suite (+ module tests from|
|all|members)|||
|├── <br>fil|data/<br>es|# [M1]|Built-in preset graphs & DIMACS .col benchmark|
|├── <br>rep|results/<br>ort|# [M6]|Exported CSV tables and figures for the final|
|├── <br>├──|report/<br>requirements.txt|# [All]<br># [M1]|Individual report section drafts<br>Python package dependencies|
|└──|README.md|# [M1]|One-command setup and run instructions|



Final Deliverables & Definition of Done: (1) Clean Python repository runnable via one command; (2) Working UI supporting input, parameter tuning, and visualisations; (3) Multi-seed experimental benchmarks; (4) Complete report containing all 7 mandatory sections (Project idea, Main functionalities, Similar applications, Literature review of 4–6 papers, Dataset clarification, Algorithms & results, Development platform & member roles); (5) Successful live team demo and discussion where all pytest suites pass and every member can explain the full architecture. 

## Part 2: Fair Task Distribution (6 Members) 

### 2.1 Workload Distribution Principles 

Each member owns one self-contained code module, writes unit tests for that module, drafts their assigned report section, and summarizes one research paper for the literature review (6 members = 6 papers). To eliminate blocking dependencies, the entire team agrees on the Interface Contract (Section 2.2) on Day 1 so everyone can start building immediately against mock objects. 

|ID|Role|Owned Files|Hours|Report Sections|Literature Paper<br>Topic|
|---|---|---|---|---|---|
|M1|Team Lead + Graph|graph_model.py ,|~28|(1) Project idea, (7)|Graph colouring|
||Model & I/O|common.py ,||Platform & Roles|survey &|
|||README.md|||applications|



Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 5 of 15 

|ID|Role|Owned Files|Hours|Report Sections|Literature Paper<br>Topic|
|---|---|---|---|---|---|
|M2|Backtracking Solver|backtracking.py|~26|(6-A) Backtracking<br>details & trace|Exact &<br>constructive<br>methods (DSATUR,<br>Welsh-Powell)|
|M3|Genetic Algorithm|ga.py ,<br>ga_operators.py|~28|(6-B) GA design &<br>operators|Genetic algorithms<br>for graph colouring|
|M4|Memetic Algorithm &<br>Tuning|local_search.py ,<br>ma.py|~28|(6-C) MA &<br>parameter tuning|Memetic / hybrid<br>evolutionary<br>algorithms|
|M5|UI & Visualisation|app.py|~30|(2) Main<br>functionalities +<br>screenshots|Graph visualisation<br>& interactive solvers|
|M6|Metrics, Tests,<br>Experiments & Report|metrics.py ,<br>benchmark.py ,<br>tests/|~30|(3) Similar apps, (5)<br>Dataset, (6) Results<br>& assembly|Graph colouring<br>benchmarking &<br>DIMACS|



### 2.2 The Interface Contract (Finalize on Day 1) 

M1 must commit common.py with these exact data structures and function signatures within the first 24 hours. No signature may be altered without notifying the entire team. 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 6 of 15 

from dataclasses import dataclass, field from typing import Dict, List, Optional Colouring = Dict[str, int]  # e.g., {"A": 0, "B": 1, ...}, values in 0..k-1 @dataclass class GAParams: pop_size: int = 50 generations: int = 200 crossover_rate: float = 0.8 mutation_rate: float = 0.05      # Per-gene mutation probability elite_count: int = 2 selection: str = "tournament"    # "tournament" | "roulette" tournament_size: int = 3 patience: int = 50               # Early stop if no improvement ls_iterations: int = 20          # MA only: hill-climbing pass limit ls_rate: float = 1.0             # MA only: fraction of offspring improved seed: Optional[int] = None @dataclass class Result: algorithm: str                   # "Backtracking" | "GA" | "MA" success: bool                    # True if valid colouring found colouring: Optional[Colouring]   # None if failed k_used: Optional[int]            # Number of colours used in solution conflicts: int                   # 0 if valid time_ms: float iterations: int                  # BT: search steps | GA/MA: generations backtracks: int = 0              # BT only history: List[int] = field(default_factory=list)  # Best conflicts per generation log: List[str] = field(default_factory=list)      # Human-readable execution trace timed_out: bool = False # Graph API (M1): # g = Graph.from_edges(["A", "B", "C"], [("A", "B"), ("B", "C")]) # g.vertices -> list[str], g.adj -> dict[str, set[str]], g.edges -> list[tuple] # g.degree(v), g.count_conflicts(colouring), g.is_valid(colouring) # Solver Signatures (M2, M3, M4) - all iterate over k internally: def solve_backtracking(g, timeout_s: float = 10.0) -> Result: ... def solve_ga(g, params: GAParams) -> Result: ... def solve_ma(g, params: GAParams) -> Result: ... 

Contract Rules: (1) Vertices are strings and colours are zero-indexed integers; (2) Every solver must return a Result object even when failing ( success=False ); (3) Conflicts must always be computed via g.count_conflicts() ; (4) All stochastic operations must respect seed . 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 7 of 15 

### 2.3 Individual Member Task Cards 

#### M1: Team Lead + Graph Model & I/O 

- Core Tasks: Implement Graph (bidirectional edges, duplicate filtering, self-loop rejection, degree , neighbors , copy ), count_conflicts , and is_valid . Write parsers for plain text ( A 

- B ), CSV ( u,v ), and DIMACS .col files ( p edge n m , e u v ) with clear validation error messages. 

- Generators & Bounds: Implement random_graph(n, p, seed) , greedy_upper_bound(g) , clique_lower_bound(g) , and presets: 7-course exam (χ=3), Petersen (χ=3), Cycle C5 (χ=3), 

- Complete K5 (χ=5), Bipartite K3,3 (χ=2), and Grötzsch (11 vertices, χ=4). 

- Leadership & Report: Initialize Git repository, requirements.txt , README.md , PR review rules, weekly sync notes, run_demo.py , and write Report Sections (1) and (7). 

- Done When: Any member can import Graph , load any preset or file without assistance, and all graph unit tests pass. 

#### M2: Backtracking Search Solver 

- Core Tasks: Implement backtrack_k(g, k) to find an exact k-colouring and solve_backtracking(g, timeout_s) looping k from the lower bound to upper bound. 

- Optimisations & Logging: Add highest-degree-first vertex ordering (DSATUR optional) and symmetry breaking (fix first vertex to colour 0; allow subsequent vertices at most one new unused colour). Record steps , backtracks , human-readable log strings ( assign , reject , backtrack ), and periodic timeout checks returning timed_out=True cleanly. 

- Report & Done When: Write Section (6-A) with pseudocode, complexity analysis, before/after step reduction table, and trace walkthrough. Done when all presets return exact χ without freezing the UI. 

#### M3: Genetic Algorithm Solver 

- Core Tasks: Build standalone functions in ga_operators.py (tournament & roulette selection, one-point crossover, per-gene random mutation) so M4 can import them directly without modification. 

- Evolution Loop: Implement fitness 1 / (1 + conflicts) , elitism, stopping criteria <mark>(</mark> conflicts == 0 , max generations, patience ), per-generation conflict history , solve_ga_fixed_k , and solve_ga with the k-loop. 

- Report & Done When: Write Section (6-B). Done when solve_ga solves presets reproducibly under fixed seeds and M4 integrates ga_operators.py seamlessly. 

#### M4: Memetic Algorithm & Parameter Tuning 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 8 of 15 

- Core Tasks: Implement randomized hill-climbing in local_search.py (for each conflicting vertex, move it to the colour minimizing neighbour conflicts until a local optimum or 

- ls_iterations ). Build ma.py by importing M3's operators and applying local search to offspring 

- at probability ls_rate . 

- Tuning Study & Defaults: Evaluate 3–4 parameters ( pop_size , mutation_rate , 

- crossover_rate , ls_iterations , selection ) one variable at a time across 10 seeds, 

- compare GA vs. MA quality/runtime, and supply recommended UI defaults and slider ranges to M5. 

- Report & Done When: Write Section (6-C) analyzing experimental trends. Done when MA runs in the UI and parameter tuning plots/CSVs are complete. 

#### M5: UI & Visualisation 

- Core Tasks: Build app.py (Streamlit recommended, prototype with mock solvers in Week 1). Provide manual text input, random graph controls, preset dropdown, file uploader, algorithm selector (BT, GA, MA, Compare All), and parameter sliders. 

- Visualisation & Tabs: Render colour-coded graphs using networkx + matplotlib (highlighting conflict edges in red when invalid) across four tabs: Visualization , Convergence , Comparison , and Log . Add clean error messages, large-graph warnings for BT, and PNG/CSV 

- download buttons. 

- Report & Done When: Write Section (2) with UI screenshots. Done when an outside user can run graphs and interpret outputs intuitively. 

#### M6: Metrics, Testing, Experiments & Report Integration 

- Core Tasks: Build metrics.py using time.perf_counter() for multi-seed mean/std statistics and comparison DataFrames. Build benchmark.py to run presets, DIMACS graphs, and random graphs, exporting CSVs and plots to results/ . 

- Testing & Integration: Write comprehensive pytest suites verifying validation, known preset χ values, solver honesty (never reporting success=True when conflicts > 0 ), seed determinism, and full-pipeline integration. 

- Report & Done When: Write Sections (3) Similar applications and (5) Dataset, merge all member sections into a unified report and slide deck, and verify every reported figure is reproducible with one command. 

### 2.4 Cross-Training & Mock Viva Preparation 

To ensure every member can defend the entire project during the live evaluation: conduct pair code reviews (M1↔M5, M2↔M6, M3↔M4), hold weekly 15-minute walkthroughs tracing each module on paper, and pass a pre-submission Mock Viva covering these 12 core questions: 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 9 of 15 

|#|Viva Question|Concise Answer|
|---|---|---|
|1|What isχ(G) and why is graph colouring hard?|Minimum colours for a valid colouring; NP-hard, so no<br>fast algorithm guarantees optimal solutions for all graphs.|
|2|How is a chromosome encoded?|A list of lengthnwhere each gene stores a vertex's colour<br>index (<br>0…k−1 ).|
|3|Why use fitness =<br>1 / (1 + conflicts) ?|Converts conflict minimisation into fitness maximisation in<br>(0, 1]while avoiding division by zero.|
|4|How does MA differ from GA?|MA applies hill-climbing local search to offspring after<br>variation to repair conflicts.|
|5|What is pruning in Backtracking?|Immediately abandoning a search branch the moment an<br>assigned colour causes a neighbour conflict.|
|6|Why does Backtracking slow down on large<br>graphs?|Its search tree grows exponentially—up toO(k<sup>n</sup>)in the<br>worst case.|
|7|How do GA and MA determineχ(G)?|By testing increasing values ofkfrom the lower bound<br>and returning the firstkachieving<br>conflicts = 0 .|
|8|What happens when<br>mutation_rate = 0 ?|Lost colour alleles cannot be reintroduced, causing<br>premature convergence on suboptimal solutions.|
|9|Why is there no ML training dataset?|Graph colouring is combinatorial optimisation on a single<br>graph instance, not supervised learning.|
|10|How is solution validity verified?|Every solver's output is checked by M1's standardized<br>g.is_valid(colouring)method.|
|11|What is elitism?|Copying the highest-fitness individuals directly into the<br>next generation unchanged.|
|12|How was algorithm comparison kept fair?|Identical graphs, identical random seeds, matched<br>evaluation budgets, and multi-run averaging.|



### 2.5 Four-Week Execution Timeline 

|Timeframe|Team Objectives|Key Milestone|
|---|---|---|
|Days 1–2|Read guide, lock Interface Contract & UI framework; M1<br>pushes<br>common.pyand<br>Graphstub.|Contract frozen on GitHub|
|Week 1|Build module skeletons using mocks; M3 pushes<br>ga_operators.py ; M5 builds UI with mock solver.|Working mock UI + operators|
|Week 2|Integrate real Backtracking and GA solvers into the UI;<br>begin unit testing.|BT & GA live in UI|
|Week 3|Integrate MA, enable "Compare All", execute parameter<br>tuning & benchmark scripts.|Initial benchmark CSVs & plots|
|Week 4|Assemble unified report, design slides, conduct Mock<br>Viva rehearsals, and submit.|Final submission & viva<br>readiness|



Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 10 of 15 

## Part 3: Complete Project Simulation 

### 3.1 Dataset Clarification for the Report 

Do we need a dataset? No—not in the Machine Learning sense. Because graph colouring is a combinatorial optimisation problem rather than predictive modelling, there is no model training and no train/test split. Instead, benchmarks come from four sources: (1) manual user graphs, (2) seeded Erdős–Rényi random graphs G(n, p) for scalability tests, (3) built-in presets with mathematically proven χ, and (4) public DIMACS Graph Colouring .col benchmark instances (e.g., myciel3 , queen5_5 ). Document this explicitly in Report Section 5. 

### 3.2 Simulation Scenario: 7-Course Exam Schedule 

Consider a university scheduling exams for 7 courses (vertices A–G ). An edge connects two courses whenever at least one student is enrolled in both (11 edges total; sum of degrees = 22): 

|Vertex|Course Name|Conflicting Neighbours (Shared Students)|Degree|
|---|---|---|---|
|A|AI|B, C, D|3|
|B|Databases|A, C, E|3|
|C|Operating Systems|A, B, D, E|4|
|D|Networks|A, C, F|3|
|E|Algorithms|B, C, F, G|4|
|F|Statistics|D, E, G|3|
|G|Compilers|E, F|2|



### 3.3 Step-by-Step System Trace 

1. Validation & Bounds (M1): The parser verifies all 11 edges exist, confirms zero self-loops or duplicates, builds the adjacency list, and computes lower_bound = 3 (triangle A-B-C ) and upper_bound = 5 (Δ + 1 = 4 + 1). 

#### 2. Backtracking Trace (Highest Degree First: C, E, A, B, D, F, G) 

Testing k = 2 (Fails & Proves Impossibility): Assigns C=0 → rejects E=0 , assigns E=1 → rejects A=0 , assigns A=1 → rejects B=0 and B=1 (DEAD END because B touches C=0, A=1, and E=1). Backtracking exhausts C=1 identically after 14 attempts and 6 backtracks, proving 2 time slots are impossible. 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 11 of 15 

|Step #|Solver Action (k = 3)|Reasoning|
|---|---|---|
|1|assign C=0|First vertex in degree order receives colour 0.|
|2–3|reject E=0 →<br>assign<br>E=1|E is adjacent to C(0), so it takes colour 1.|
|4–5|reject A=0 →<br>assign<br>A=1|A touches C(0) but not E(1), so colour 1 is valid.|
|6–8|reject B=0, 1 →<br>assign<br>B=2|B touches C(0), A(1), and E(1), requiring colour 2.|
|9–11|reject D=0, 1 →<br>assign<br>D=2|D touches C(0) and A(1), so colour 2 is valid.|
|12|assign F=0|F touches D(2) and E(1), so colour 0 is valid.|
|13–15|reject G=0, 1 →<br>assign<br>G=2|G touches F(0) and E(1), completing the valid colouring with0<br>backtracks.|



3. GA & MA Execution at k = 3 (seed = 42, pop = 30) 

   - GA Walkthrough: With gene order [A, B, C, D, E, F, G] , a random chromosome [2, 0, 0, 2, 1, 0, 0] has 3 edge conflicts ( A-D , B-C , F-G ), giving fitness = 1 / (1 + 3) = 0.25 . One-point crossover after index 3 between Parent 1 ( [2,0,0 | 2,1,0,0] ) and Parent 2 ( [1,2,0 | 0,1,0,2] <mark>)</mark> produces Child 2 ( [1,2,0,2,1,0,0] ) with 1 conflict. Mutating gene D in Child 1 from 0 to 1 reduces its conflicts from 3 to 1. Across generations at k = 3, best conflicts drop 2 → 2 → 1 → 1 → 0 <mark>,</mark> solving at Generation 4 in 18.75 ms. 

   - MA Hill-Climbing Walkthrough: Taking the exact same 3-conflict chromosome [2, 0, 0, 2, 1, 0, 0] <mark>,</mark> local search reassigns A: 2→1 (2 conflicts left), B: 0→2 (1 conflict left), and G: 0→2 (0 conflicts left), producing valid solution [1, 2, 0, 2, 1, 0, 2] immediately at Generation 0 in 43.96 ms. 

### 3.4 Performance Comparison & Scaling 

Exam Schedule Outcome (χ = 3): Slot 0: Operating Systems, Statistics | Slot 1: AI, Algorithms | Slot 2: Databases, Networks, Compilers. Backtracking solved it in 0.12 ms (31 total steps across k=1..3), GA in 18.75 ms (Gen 4), and MA in 43.96 ms (Gen 0). 

|Random Graph|Trueχ|BT Steps|BT Time|GA k (5 runs)|GA Time|MA k /|Time|
|---|---|---|---|---|---|---|---|
|n=10, 13 edges|3|46|0.1 ms|3 (5/5)|77 ms|3 (5/5)|/ 150 ms|
|n=20, 70 edges|5|7,264|4.5 ms|5–6 (avg 5.4)|532 ms|5 (5/5)|/ 1,628 ms|
|n=30, 134 edges|5|45,934|29.0 ms|6–7 (avg 6.4)|1,137 ms|5 (5/5)|/ 2,744 ms|
|n=50, 231 edges|5|6,809,480|4,287.0 ms|6–8 (avg 7.0)|2,092 ms|5 (5/5)|/ 4,997 ms|



Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 12 of 15 

Experimental Conclusions: Backtracking guarantees optimality, but its search steps grow exponentially (46 → 6.8 million), requiring symmetry breaking and timeouts on larger graphs. GA runs quickly but fails to reach χ = 5 on 30- and 50-vertex graphs (stagnating around 2.2 conflicts). MA achieves the exact optimal χ = 5 on 100% of runs across all tested graphs, trading roughly 2–3× higher runtime than GA for superior solution quality. 

### 3.5 Parameter Tuning Insights 

Evaluated on a 30-vertex, 134-edge graph at k = 5 over 60 generations (mean final conflicts across 10 seeds; lower is better): 

|Mutation Rate|GA Avg|MA Avg|Population Size|GA Avg|MA Avg|
|---|---|---|---|---|---|
|(pop=40)|||(mut=0.05)|||
|0.00|12.3|0.2|10|5.4|0.4|
|0.01|3.5|0.2|30|3.2|0.1|
|0.05|2.1|0.0|100|1.8|0.0|
|0.20|7.9|0.0|—|—|—|



Key Findings: Setting mutation_rate = 0 causes severe premature convergence in GA (12.3 conflicts), while excessive mutation ( 0.20 ) degrades GA toward random search (7.9 conflicts). Increasing population size steadily improves GA (5.4 → 1.8) at proportional runtime cost, whereas MA remains highly robust across parameter settings thanks to hill-climbing. 

### 3.6 Final UI Design, Error Handling & 3-Minute Demo Script 

UI Structure: (1) Graph Input Panel (manual text, random generator, presets, file upload); (2) Algorithm Selector (BT, GA, MA, Compare All); (3) Parameter Sliders; and (4) Four Output Tabs— Visualization (before/after graph + legend + red conflict highlights), Convergence (GA vs. MA conflict curves), Comparison (metrics table + bar charts), and Log (Backtracking trace). 

Required Edge-Case Messages: Self-loop ( C-C ) → "Self-loops make colouring impossible (C-C). Please remove it." | Undefined vertex → "Vertex Z is not defined." | Empty input → "Graph is empty: add at least one vertex." | Timeout → "Backtracking timed out after N s. Showing best colouring found / try GA or MA." | Zero edges → Valid colouring with χ = 1. 

3-Minute Live Demo Script: (1) Select the Exam schedule (7 courses) preset → (2) Highlight adjacency list and bounds (3 ≤ χ ≤ 5) → (3) Run Backtracking and inspect the step trace in Log → (4) Run GA and MA and inspect Convergence → (5) Set mutation_rate = 0 in GA to show premature convergence → (6) Generate a 30-vertex random graph and run Compare All → (7) Enter C-C to demonstrate validation error handling → (8) Export results to CSV. 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 13 of 15 

## Appendices 

### Appendix A: Starter Code Skeletons 

# backtracking.py (M2) def backtrack_k(g, k, order, stats, log): colouring = {} def safe(v, c): # TODO: Return True iff no neighbour of v currently has colour c pass def solve(i): if i == len(order): return True v = order[i] for c in range(k): stats["steps"] += 1 if safe(v, c): colouring[v] = c log.append(f"assign {v}={c}") if solve(i + 1): return True del colouring[v] stats["backtracks"] += 1 log.append(f"backtrack {v}") else: log.append(f"reject {v}={c}") return False return colouring if solve(0) else None # ga.py (M3) & local_search.py (M4) def fitness(chromosome, g, vertices): conflicts = g.count_conflicts(dict(zip(vertices, chromosome))) return 1.0 / (1.0 + conflicts) def local_search(chromosome, g, vertices, k, max_iter): # For each conflicting vertex: move it to the colour (0..k-1) that yields # the fewest conflicting neighbours. Repeat until local optimum or max_iter. pass 

### Appendix B: Final Submission Checklist & Quick Glossary 

Codebase: Runs from a fresh clone with one command; complete requirements.txt ; all 

- pytest suites pass; all 3 solvers return valid colourings on every preset; no hardcoded file paths; 

- deterministic seeds; clean comments. 

- Report & Discussion: All 7 mandatory sections complete; architecture, workflow, and algorithm flowcharts included; multi-run results reported with mean and standard deviation; all plots titled and labelled; every member passes the 12-question Mock Viva; live demo rehearsed twice with a backup recording ready. 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 14 of 15 

Glossary Summary: Vertex/Edge (node/connection) • Chromatic number χ (minimum valid colours) • Chromosome/Gene (full candidate colouring list / single vertex colour) • Elitism (preserving top individuals unchanged) • Hill-climbing (iterative local conflict repair) • Premature convergence (loss of diversity stalling on a suboptimal solution) • Pruning (cutting off conflicting search branches immediately) • Ground truth (exact proven solution used as benchmark reference). 

Graph Colouring Problem Solver — Team Guide (AI310 / CS361) 

Page 15 of 15 

