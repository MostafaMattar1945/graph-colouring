"""
app.py - Graph Colouring Problem Solver
Interactive Evaluation Suite: Backtracking, Genetic Algorithm, and Memetic Algorithm
"""

import io
from typing import Dict, List, Optional, Tuple

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st

# M1 Core Data Structures & Graph Model
from src.common import Colouring, GAParams, Graph, Result
from src.graph_model import (
    EXPECTED_CHI,
    GraphError,
    clique_lower_bound,
    greedy_upper_bound,
    list_presets,
    load_preset,
    parse_csv,
    parse_dimacs,
    parse_text,
    random_graph,
)

# M2, M3, M4 Solvers
from src.backtracking import solve_backtracking
from src.ga import solve_ga
from src.ma import solve_ma


# -----------------------------------------------------------------------------
# Solver Dispatch
# -----------------------------------------------------------------------------
def execute_solver(algorithm: str, g: Graph, params: GAParams, bt_timeout: float) -> Result:
    """Dispatches execution to the corresponding solver."""
    if algorithm == "Backtracking":
        return solve_backtracking(g, timeout_s=bt_timeout)
    elif algorithm == "GA":
        return solve_ga(g, params)
    elif algorithm == "MA":
        return solve_ma(g, params)
    raise ValueError(f"Unknown algorithm: {algorithm}")


# -----------------------------------------------------------------------------
# UI helpers (pure functions, unit-tested in tests/test_ui.py)
# -----------------------------------------------------------------------------
def describe_result(result: Result, timeout_s: Optional[float] = None) -> Tuple[str, str]:
    """Return (level, message) for a solver result.

    level is one of "success", "warning", "error" (the matching st.* function).
    The timeout case is checked FIRST: a timed-out Backtracking run still returns a
    valid (greedy) colouring with success=True, and must not be shown as an optimum.
    """
    if result.timed_out:
        limit = f" after {timeout_s:g}s" if timeout_s is not None else ""
        valid = result.success and result.conflicts == 0
        return "warning", (
            f"{result.algorithm} timed out{limit}. Showing the best colouring found "
            f"(k = {result.k_used}, {'valid' if valid else 'NOT valid'}, NOT proven optimal). "
            "Try GA or MA, or increase the timeout."
        )
    if not result.colouring:
        return "warning", (
            f"{result.algorithm} did not find a valid colouring "
            f"(best attempt: {result.conflicts} conflicting edge(s) with k = {result.k_used}). "
            "Try more generations, a larger population, or the Backtracking solver."
        )
    if result.success and result.conflicts == 0:
        return "success", (
            f"Valid colouring found ({result.algorithm}): "
            f"k = {result.k_used}, conflicts = 0, runtime = {result.time_ms:.2f} ms"
        )
    return "error", f"Invalid colouring: contains {result.conflicts} conflicting edge(s)."


def optimality_label(
    result: Result,
    known_chi: Optional[int] = None,
    proven_chi: Optional[int] = None,
) -> str:
    """Text for the 'Optimal' column of the comparison table.

    Backtracking proves optimality only when it finishes without a timeout.
    GA/MA are heuristics: they are compared with the known chi (preset) or with the
    chi proved by Backtracking in the same run (Compare All).
    """
    if result.timed_out:
        return "Not proven (timeout)"
    if not result.success or result.k_used is None:
        return "No valid colouring"
    if result.algorithm == "Backtracking":
        return f"Proved optimal (χ = {result.k_used})"
    chi = known_chi if known_chi else proven_chi
    if chi is None:
        return f"k = {result.k_used} (χ unknown)"
    if result.k_used == chi:
        return f"Optimal (k = χ = {chi})"
    if result.k_used > chi:
        return f"Sub-optimal (k = {result.k_used}, χ = {chi})"
    return f"Inconsistent (k = {result.k_used} < χ = {chi})"


def decode_upload(raw: bytes) -> str:
    """Decode an uploaded file. Handles UTF-8 with BOM (Excel/Windows) and never crashes."""
    try:
        return raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return raw.decode("latin-1")


def _stretch(widget, *args, **kwargs):
    """Call a Streamlit widget at full width on old and new Streamlit versions.

    New versions use width="stretch"; use_container_width was deprecated and removed.
    """
    try:
        return widget(*args, width="stretch", **kwargs)
    except Exception:  # older Streamlit: 'width' not accepted in this form
        return widget(*args, use_container_width=True, **kwargs)


# -----------------------------------------------------------------------------
# Graph Visualisation Engine
# -----------------------------------------------------------------------------
PALETTE = [
    "#4E79A7", "#F28E2B", "#E15759", "#76B7B2", "#59A14F",
    "#EDC948", "#B07AA1", "#FF9DA7", "#9C755F", "#BAB0AC",
    "#1F77B4", "#FF7F0E", "#2CA02C", "#D62728", "#9467BD",
    "#8C564B", "#E377C2", "#7F7F7F", "#BCBD22", "#17BECF"
]


def render_graph_figure(g: Graph, colouring: Optional[Colouring] = None, layout_pos: Optional[dict] = None) -> plt.Figure:
    """
    Renders graph with colour-coded vertices.
    Conflict edges are highlighted with dashed crimson lines.
    """
    nx_g = nx.Graph()
    nx_g.add_nodes_from(g.vertices)
    nx_g.add_edges_from(g.edges)

    if layout_pos is None or set(layout_pos.keys()) != set(g.vertices):
        layout_pos = nx.spring_layout(nx_g, seed=42)

    fig, ax = plt.subplots(figsize=(8.0, 5.0))
    fig.patch.set_alpha(0.0)
    ax.patch.set_alpha(0.0)
    ax.clear()

    # Determine node colours
    node_colors = []
    for v in nx_g.nodes():
        if colouring and v in colouring:
            c_idx = colouring[v]
            color = PALETTE[c_idx % len(PALETTE)]
        else:
            color = "#808080"
        node_colors.append(color)

    # Separate normal edges from conflicting monochromatic edges
    normal_edges = []
    conflict_edges = []

    for u, v in g.edges:
        if colouring and colouring.get(u) is not None and colouring.get(u) == colouring.get(v):
            conflict_edges.append((u, v))
        else:
            normal_edges.append((u, v))

    # Draw valid edges
    if normal_edges:
        nx.draw_networkx_edges(
            nx_g, layout_pos, edgelist=normal_edges,
            ax=ax, edge_color="#666666", width=1.4, alpha=0.75
        )

    # Draw conflict edges
    if conflict_edges:
        nx.draw_networkx_edges(
            nx_g, layout_pos, edgelist=conflict_edges,
            ax=ax, edge_color="#D9534F", width=3.0, style="dashed"
        )

    # Draw nodes and labels
    nx.draw_networkx_nodes(
        nx_g, layout_pos, ax=ax,
        node_color=node_colors, node_size=650,
        edgecolors="#222222", linewidths=1.5
    )
    nx.draw_networkx_labels(
        nx_g, layout_pos, ax=ax,
        font_size=10, font_family="sans-serif", font_weight="bold",
        font_color="#FFFFFF"
    )

    ax.set_axis_off()
    fig.tight_layout()
    return fig


# -----------------------------------------------------------------------------
# Main Application
# -----------------------------------------------------------------------------
def main():
    st.set_page_config(
        page_title="Graph Colouring Problem Solver",
        layout="wide",
        initial_sidebar_state="expanded"
    )

    # Clean Header
    st.title("Graph Colouring Problem Solver")
    st.caption("Benchmark and comparative analysis: Backtracking, Genetic Algorithm, and Memetic Algorithm")
    st.markdown("---")

    # -------------------------------------------------------------------------
    # Sidebar: Input Panel & Hyperparameters
    # -------------------------------------------------------------------------
    with st.sidebar:
        st.header("Configuration")

        # 1. Graph Input
        st.subheader("1. Graph Input")
        input_method = st.radio(
            "Input Method:",
            ["Preset Benchmark", "Manual Text", "Random Generator G(n, p)", "Upload File"],
            label_visibility="collapsed"
        )

        current_graph: Optional[Graph] = None
        known_chi: Optional[int] = None
        validation_error: Optional[str] = None

        if input_method == "Preset Benchmark":
            preset_labels = {
                "exam_schedule": "Exam Scheduling (7 courses) [χ=3]",
                "petersen": "Petersen Graph (10 vertices) [χ=3]",
                "cycle_c5": "Cycle C5 (5 vertices) [χ=3]",
                "complete_k5": "Complete K5 (5 vertices) [χ=5]",
                "bipartite_k33": "Bipartite K3,3 (6 vertices) [χ=2]",
                "grotzsch": "Grötzsch Graph (11 vertices) [χ=4]",
            }
            preset_keys = list(EXPECTED_CHI.keys())
            preset_choice = st.selectbox(
                "Preset Graph:",
                preset_keys,
                format_func=lambda k: preset_labels.get(k, k)
            )
            try:
                current_graph = load_preset(preset_choice)
                known_chi = EXPECTED_CHI.get(preset_choice)
            except GraphError as e:
                validation_error = str(e)

        elif input_method == "Manual Text":
            st.caption("Format: 'u v' or 'u-v' per line / comma-separated")
            sample_text = "A B\nB C\nC D\nD E\nE A"
            raw_text = st.text_area("Edge Input:", value=sample_text, height=120)
            if raw_text.strip():
                try:
                    current_graph = parse_text(raw_text)
                except GraphError as e:
                    validation_error = str(e)

        elif input_method == "Random Generator G(n, p)":
            col_n, col_p = st.columns(2)
            with col_n:
                n_val = st.slider("Vertices (n):", min_value=3, max_value=35, value=10)
            with col_p:
                p_val = st.slider("Probability (p):", min_value=0.05, max_value=0.90, value=0.30, step=0.05)
            rand_seed = st.number_input("Random Seed:", value=42, step=1)
            try:
                current_graph = random_graph(n_val, p_val, seed=int(rand_seed))
            except GraphError as e:
                validation_error = str(e)

        elif input_method == "Upload File":
            uploaded_file = st.file_uploader("Upload Graph (.txt, .csv, .col):", type=["txt", "csv", "col"])
            if uploaded_file is not None:
                content = decode_upload(uploaded_file.read())
                filename = uploaded_file.name.lower()
                try:
                    if filename.endswith(".csv"):
                        current_graph = parse_csv(content)
                    elif filename.endswith(".col"):
                        current_graph = parse_dimacs(content)
                    else:
                        current_graph = parse_text(content)
                except GraphError as e:
                    validation_error = str(e)
            else:
                st.info("Select a .txt, .csv, or DIMACS .col file.")

        st.markdown("---")

        # 2. Algorithm Selection
        st.subheader("2. Algorithm Selection")
        algo_choice = st.radio(
            "Select Solver:",
            ["Backtracking", "Genetic Algorithm (GA)", "Memetic Algorithm (MA)", "Compare All"],
            index=0
        )

        if current_graph and len(current_graph.vertices) > 15 and algo_choice in ["Backtracking", "Compare All"]:
            st.warning("Graph contains > 15 vertices. Backtracking worst-case complexity is O(kⁿ) and may reach timeout.")

        st.markdown("---")

        # 3. Hyperparameters
        st.subheader("3. Hyperparameters")
        bt_timeout = 10.0
        ga_params = GAParams(seed=42)

        if algo_choice in ["Backtracking", "Compare All"]:
            bt_timeout = st.slider("Backtracking Timeout (s):", min_value=1.0, max_value=30.0, value=10.0, step=1.0)

        if algo_choice in ["Genetic Algorithm (GA)", "Memetic Algorithm (MA)", "Compare All"]:
            with st.expander("GA / MA Parameters", expanded=(algo_choice != "Backtracking")):
                col_pop, col_gen = st.columns(2)
                with col_pop:
                    ga_params.pop_size = st.slider("Population:", min_value=10, max_value=200, value=50, step=10)
                with col_gen:
                    ga_params.generations = st.slider("Generations:", min_value=20, max_value=500, value=200, step=20)

                col_cr, col_mut = st.columns(2)
                with col_cr:
                    ga_params.crossover_rate = st.slider("Crossover Rate:", min_value=0.1, max_value=1.0, value=0.8, step=0.05)
                with col_mut:
                    ga_params.mutation_rate = st.slider("Mutation Rate:", min_value=0.0, max_value=0.5, value=0.05, step=0.01)

                col_sel, col_elite = st.columns(2)
                with col_sel:
                    ga_params.selection = st.selectbox("Selection:", ["tournament", "roulette"])
                with col_elite:
                    ga_params.elite_count = st.slider("Elite Count:", min_value=0, max_value=10, value=2)

                col_tour, col_pat = st.columns(2)
                with col_tour:
                    ga_params.tournament_size = st.slider("Tournament Size:", min_value=2, max_value=8, value=3)
                with col_pat:
                    ga_params.patience = st.slider("Patience (Early Stop):", min_value=10, max_value=100, value=50, step=10)

                ga_params.seed = int(st.number_input("Solver Seed:", value=42, step=1))

                if algo_choice in ["Memetic Algorithm (MA)", "Compare All"]:
                    st.caption("Memetic Local Search:")
                    col_ls_it, col_ls_rt = st.columns(2)
                    with col_ls_it:
                        ga_params.ls_iterations = st.slider("LS Iterations:", min_value=5, max_value=50, value=20, step=5)
                    with col_ls_rt:
                        ga_params.ls_rate = st.slider("LS Rate:", min_value=0.1, max_value=1.0, value=1.0, step=0.1)

        st.markdown("---")
        run_clicked = _stretch(st.button, "Run Solver", type="primary")

    # -------------------------------------------------------------------------
    # Main Dashboard
    # -------------------------------------------------------------------------
    if validation_error:
        st.error(f"Input Error: {validation_error}")
        return

    if not current_graph or len(current_graph.vertices) == 0:
        st.info("Select or define a graph in the sidebar to begin.")
        return

    # Cache graph node layout so positions stay fixed between interactions
    graph_key = (tuple(sorted(current_graph.vertices)), tuple(sorted(current_graph.edges)))
    if "graph_key" not in st.session_state or st.session_state["graph_key"] != graph_key:
        st.session_state["graph_key"] = graph_key
        nx_g = nx.Graph(current_graph.edges)
        nx_g.add_nodes_from(current_graph.vertices)
        st.session_state["layout_pos"] = nx.spring_layout(nx_g, seed=42)
        st.session_state["results"] = {}

    layout_pos = st.session_state.get("layout_pos")

    # Bounds
    lb = clique_lower_bound(current_graph)
    ub = greedy_upper_bound(current_graph)

    # Summary Metrics
    m_col1, m_col2, m_col3, m_col4 = st.columns(4)
    with m_col1:
        st.metric("Vertices (|V|)", len(current_graph.vertices))
    with m_col2:
        st.metric("Edges (|E|)", len(current_graph.edges))
    with m_col3:
        st.metric("Theoretical Bounds", f"{lb} ≤ χ ≤ {ub}")
    with m_col4:
        st.metric("Known χ(G)", known_chi if known_chi else "Unknown")

    # Execution
    if run_clicked:
        with st.spinner("Running solver..."):
            results_dict = {}
            if algo_choice == "Compare All":
                results_dict["Backtracking"] = execute_solver("Backtracking", current_graph, ga_params, bt_timeout)
                results_dict["GA"] = execute_solver("GA", current_graph, ga_params, bt_timeout)
                results_dict["MA"] = execute_solver("MA", current_graph, ga_params, bt_timeout)
            else:
                key = "Backtracking" if "Backtracking" in algo_choice else ("GA" if "GA" in algo_choice else "MA")
                results_dict[key] = execute_solver(key, current_graph, ga_params, bt_timeout)

            st.session_state["results"] = results_dict

    results: Dict[str, Result] = st.session_state.get("results", {})

    # -------------------------------------------------------------------------
    # Analytical Tabs
    # -------------------------------------------------------------------------
    tab1, tab2, tab3, tab4 = st.tabs([
        "Visualisation",
        "Convergence",
        "Comparison",
        "Log"
    ])

    # -------------------------------------------------------------------------
    # Tab 1: Visualisation
    # -------------------------------------------------------------------------
    with tab1:
        if results:
            if len(results) > 1:
                selected_algo = st.radio(
                    "Inspect Colouring:",
                    list(results.keys()),
                    horizontal=True
                )
                active_result = results[selected_algo]
            else:
                active_result = next(iter(results.values()))

            level, message = describe_result(active_result, bt_timeout)
            getattr(st, level)(message)

            if active_result.colouring:
                fig = render_graph_figure(current_graph, active_result.colouring, layout_pos)
                st.pyplot(fig)

                # Colour groupings
                colour_groups: Dict[int, List[str]] = {}
                for v, c in active_result.colouring.items():
                    colour_groups.setdefault(c, []).append(v)

                st.markdown("##### Colour Assignment")
                legend_cols = st.columns(min(len(colour_groups), 5) if colour_groups else 1)
                for idx, (c_id, v_list) in enumerate(sorted(colour_groups.items())):
                    col = legend_cols[idx % len(legend_cols)]
                    hex_color = PALETTE[c_id % len(PALETTE)]
                    col.markdown(
                        f"<div style='border-left: 4px solid {hex_color}; padding-left: 8px; margin-bottom: 6px;'>"
                        f"<b>Colour {c_id}</b>: {', '.join(v_list)}</div>",
                        unsafe_allow_html=True
                    )

                # Export PNG
                buf = io.BytesIO()
                fig.savefig(buf, format="png", dpi=250, bbox_inches="tight")
                plt.close(fig)
                st.download_button(
                    label=f"Download {active_result.algorithm} Graph (PNG)",
                    data=buf.getvalue(),
                    file_name=f"{active_result.algorithm.lower()}_graph.png",
                    mime="image/png"
                )
            else:
                # No colouring to draw (e.g. GA/MA failed): show the plain graph.
                fig = render_graph_figure(current_graph, None, layout_pos)
                st.pyplot(fig)
                plt.close(fig)
        else:
            st.info("Select an algorithm and click 'Run Solver' in the sidebar.")
            fig = render_graph_figure(current_graph, None, layout_pos)
            st.pyplot(fig)
            plt.close(fig)

    # -------------------------------------------------------------------------
    # Tab 2: Convergence
    # -------------------------------------------------------------------------
    with tab2:
        st.subheader("Objective Function Convergence")
        histories_to_plot = {name: r.history for name, r in results.items() if r.history}

        if histories_to_plot:
            fig_conv, ax_conv = plt.subplots(figsize=(8.0, 4.0))
            colors = {"GA": "#1F77B4", "MA": "#2CA02C"}

            for name, hist in histories_to_plot.items():
                ax_conv.plot(
                    hist,
                    label=f"{name} ({len(hist)} generations, final conflicts = {hist[-1]})",
                    color=colors.get(name, "#7F7F7F"),
                    linewidth=2.0,
                    marker="o",
                    markersize=3.5
                )

            ax_conv.set_xlabel("Generations", fontsize=10)
            ax_conv.set_ylabel("Conflicts (Monochromatic Edges)", fontsize=10)
            ax_conv.set_title("Conflict Minimisation over Generations", fontsize=11, fontweight="bold")
            ax_conv.grid(True, linestyle="--", alpha=0.5)
            ax_conv.legend(fontsize=9)
            fig_conv.tight_layout()
            st.pyplot(fig_conv)
            plt.close(fig_conv)

            st.caption("Figure: Best conflict count per generation. Local search in the Memetic Algorithm accelerates conflict reduction.")
        else:
            st.info("Run GA, MA, or 'Compare All' to view convergence curves.")

    # -------------------------------------------------------------------------
    # Tab 3: Comparison
    # -------------------------------------------------------------------------
    with tab3:
        st.subheader("Performance Comparison")
        if results:
            bt_res = results.get("Backtracking")
            proven_chi = (
                bt_res.k_used
                if bt_res is not None and bt_res.success and not bt_res.timed_out
                else None
            )
            rows = []
            for name, r in results.items():
                rows.append({
                    "Algorithm": r.algorithm,
                    "Colours (k)": r.k_used,
                    "Conflicts": r.conflicts,
                    "Time (ms)": round(r.time_ms, 2),
                    "Steps / Gens": r.iterations,
                    "Backtracks": r.backtracks if r.algorithm == "Backtracking" else None,
                    "Valid": "Yes" if r.success and r.conflicts == 0 else "No",
                    "Timed Out": "Yes" if r.timed_out else "No",
                    "Optimal": optimality_label(r, known_chi, proven_chi),
                })
            df = pd.DataFrame(rows)
            # Integer columns with blanks (instead of mixing numbers and "N/A" text)
            for col in ("Colours (k)", "Backtracks"):
                df[col] = pd.array(df[col].tolist(), dtype="Int64")
            _stretch(st.dataframe, df)

            if len(rows) > 1:
                st.markdown("##### Execution Time (ms)")
                fig_bar, ax_bar = plt.subplots(figsize=(6, 2.8))
                ax_bar.bar(df["Algorithm"], df["Time (ms)"], color=["#4E79A7", "#F28E2B", "#59A14F"][:len(df)])
                ax_bar.set_ylabel("Time (ms)")
                fig_bar.tight_layout()
                st.pyplot(fig_bar)
                plt.close(fig_bar)

            csv_data = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="Export Results (CSV)",
                data=csv_data,
                file_name="solver_comparison.csv",
                mime="text/csv"
            )
        else:
            st.info("Execute 'Compare All' in the sidebar to generate the comparison table.")

    # -------------------------------------------------------------------------
    # Tab 4: Log
    # -------------------------------------------------------------------------
    with tab4:
        st.subheader("Execution Trace")
        if results:
            for name, r in results.items():
                with st.expander(f"{name} Trace", expanded=(len(results) == 1)):
                    if r.log:
                        st.code("\n".join(r.log), language="text")
                    else:
                        st.caption("No log entries recorded.")
        else:
            st.info("Run an algorithm to inspect search traces and decision logs.")


if __name__ == "__main__":
    main()
