"""
app.py - Graph Colouring Problem Solver
Interactive Evaluation Suite: Backtracking, Genetic Algorithm, and Memetic Algorithm
"""

import base64
import io
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st

# M1 Core Data Structures & Graph Model
from metrics import build_comparison_dataframe
from src.common import CROSSOVERS, MUTATIONS, SELECTIONS, SURVIVORS, Colouring, GAParams, Graph, Result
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


def show_fig(fig: plt.Figure) -> None:
    """Show a matplotlib figure embedded directly in the page (base64 PNG).

    st.pyplot / st.image load pictures from a /media/ URL on the Streamlit
    server; if the browser cannot fetch that URL (extensions, tracking
    protection, proxies) only the image index "0" is shown. A data URI lives
    inside the page itself, so it cannot fail that way.
    """
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, bbox_inches="tight")
    plt.close(fig)
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    st.markdown(
        f'<img src="data:image/png;base64,{encoded}" style="max-width:100%;height:auto;" alt="figure">',
        unsafe_allow_html=True,
    )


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
                content = uploaded_file.read().decode("utf-8")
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
                    ga_params.selection = st.selectbox("Parent Selection:", list(SELECTIONS))
                with col_elite:
                    ga_params.elite_count = st.slider("Elite Count:", min_value=0, max_value=10, value=2)

                col_tour, col_pat = st.columns(2)
                with col_tour:
                    ga_params.tournament_size = st.slider("Tournament Size:", min_value=2, max_value=8, value=3)
                with col_pat:
                    ga_params.patience = st.slider("Patience (Early Stop):", min_value=10, max_value=100, value=50, step=10)

                col_cx, col_mt = st.columns(2)
                with col_cx:
                    ga_params.crossover = st.selectbox("Crossover:", list(CROSSOVERS))
                with col_mt:
                    ga_params.mutation = st.selectbox(
                        "Mutation:", list(MUTATIONS),
                        format_func=lambda m: "random reset" if m == "random" else "conflict-directed",
                    )

                ga_params.survivor = st.selectbox(
                    "Survivor Selection:", list(SURVIVORS),
                    format_func=lambda s: "generational + elitism" if s == "generational" else "(mu + lambda)",
                )
                if ga_params.survivor == "mu_plus_lambda":
                    st.caption("(mu + lambda) keeps the best of parents + children, so Elite Count is not used.")

                ga_params.seed = int(st.number_input("Solver Seed:", value=42, step=1))

                if algo_choice in ["Memetic Algorithm (MA)", "Compare All"]:
                    st.caption("Memetic Local Search:")
                    col_ls_it, col_ls_rt = st.columns(2)
                    with col_ls_it:
                        ga_params.ls_iterations = st.slider("LS Iterations:", min_value=5, max_value=50, value=20, step=5)
                    with col_ls_rt:
                        ga_params.ls_rate = st.slider("LS Rate:", min_value=0.1, max_value=1.0, value=1.0, step=0.1)

        st.markdown("---")
        run_clicked = st.button("Run Solver", type="primary", use_container_width=True)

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

            if active_result and active_result.colouring:
                if active_result.timed_out:
                    # Must be checked first: the greedy fallback is a valid colouring,
                    # but it is NOT proven optimal.
                    st.warning(
                        f"Timeout ({bt_timeout}s) reached. Showing the greedy fallback colouring: "
                        f"valid, k = {active_result.k_used}, but NOT proven optimal."
                    )
                elif active_result.conflicts == 0 and active_result.success:
                    st.success(
                        f"Valid colouring found ({active_result.algorithm}): "
                        f"k = {active_result.k_used}, conflicts = 0, runtime = {active_result.time_ms:.2f} ms"
                    )
                else:
                    st.error(
                        f"{active_result.algorithm} found NO valid colouring. Showing its best attempt "
                        f"with k = {active_result.k_used}: {active_result.conflicts} conflicting edge(s) "
                        "(dashed red)."
                    )

                fig = render_graph_figure(current_graph, active_result.colouring, layout_pos)
                show_fig(fig)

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
                st.download_button(
                    label=f"Download {active_result.algorithm} Graph (PNG)",
                    data=buf.getvalue(),
                    file_name=f"{active_result.algorithm.lower()}_graph.png",
                    mime="image/png"
                )
        else:
            st.info("Select an algorithm and click 'Run Solver' in the sidebar.")
            fig = render_graph_figure(current_graph, None, layout_pos)
            show_fig(fig)

    # -------------------------------------------------------------------------
    # Tab 2: Convergence (one separate plot per algorithm, same y-axis)
    # -------------------------------------------------------------------------
    with tab2:
        st.subheader("Objective Function Convergence")
        evo = {name: r for name, r in results.items() if r.history}

        if evo:
            y_top = max(max(r.avg_history or r.history) for r in evo.values()) * 1.05 + 1
            plot_cols = st.columns(len(evo))
            for col, (name, r) in zip(plot_cols, evo.items()):
                with col:
                    color = {"GA": "#F28E2B", "MA": "#59A14F"}.get(name, "#7F7F7F")
                    fig_conv, ax_conv = plt.subplots(figsize=(6.0, 4.0))
                    ax_conv.plot(r.history, color=color, linewidth=2.2, label="Best conflicts")
                    if r.avg_history:
                        ax_conv.plot(r.avg_history, color=color, linewidth=1.5, linestyle="--",
                                     label="Population average")
                    ax_conv.set_ylim(0, y_top)
                    ax_conv.set_xlabel("Generation", fontsize=10)
                    ax_conv.set_ylabel("Conflicts (monochromatic edges)", fontsize=10)
                    ax_conv.set_title(
                        f"{name}: {len(r.history)} generations, final best = {r.history[-1]}"
                        + (f" (k={r.k_used})" if r.k_used else ""),
                        fontsize=10, fontweight="bold",
                    )
                    ax_conv.grid(True, linestyle="--", alpha=0.5)
                    ax_conv.legend(fontsize=9)
                    fig_conv.tight_layout()
                    show_fig(fig_conv)

            st.caption(
                "Curves show the run for the k that was finally reported (earlier, smaller k values "
                "that failed are listed in the Log tab). Both plots share the same y-axis."
            )
        else:
            st.info("Run GA, MA, or 'Compare All' to view convergence curves.")

    # -------------------------------------------------------------------------
    # Tab 3: Comparison
    # -------------------------------------------------------------------------
    with tab3:
        st.subheader("Performance Comparison")
        if results:
            # chi is known for presets; for other graphs a finished (non-timeout)
            # backtracking run proves it.
            chi_ref = known_chi
            bt_res = results.get("Backtracking")
            if chi_ref is None and bt_res is not None and bt_res.success and not bt_res.timed_out:
                chi_ref = bt_res.k_used
            df = build_comparison_dataframe(list(results.values()), known_chi=chi_ref, graph=current_graph)
            df["Backtracks"] = df["Backtracks"].astype(str)  # mixed int / "N/A" column
            st.dataframe(df, use_container_width=True)
            st.caption(
                f"Reference chi(G) = {chi_ref if chi_ref else 'unknown'}"
                + (" (proved by backtracking)." if chi_ref and known_chi is None else ".")
                + " 'Optimal?' compares each valid colouring with it."
            )

            if len(df) > 1:
                st.markdown("##### Execution Time (ms)")
                fig_bar, ax_bar = plt.subplots(figsize=(6, 2.8))
                ax_bar.bar(df["Algorithm"], df["Time (ms)"], color=["#4E79A7", "#F28E2B", "#59A14F"][:len(df)])
                ax_bar.set_ylabel("Time (ms)")
                fig_bar.tight_layout()
                show_fig(fig_bar)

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