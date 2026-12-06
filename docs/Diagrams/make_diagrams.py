"""Generate every report diagram in ONE consistent style.

Run from anywhere:   python docs/diagrams/make_diagrams.py
Output (PNG, next to this script):
    use_case_diagram.png, system_architecture.png, workflow_diagram.png,
    flowchart_backtracking.png, flowchart_ga_vs_ma.png
Every diagram follows the real code in src/, app.py, metrics.py and benchmark.py.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyBboxPatch, Polygon, Rectangle

OUT = Path(__file__).resolve().parent
NAVY, ORANGE, GREEN, TEAL, RED, GRAY = "#1B365D", "#D97706", "#2E7D32", "#2A7A86", "#B91C1C", "#475569"
FILL = {NAVY: "#EEF5FF", ORANGE: "#FFFBEB", GREEN: "#F0FDF4", TEAL: "#F0FDFA", RED: "#FEF2F2", GRAY: "#F1F5F9"}
TEXT = "#111827"
K = 1.2            # font boost: every label is drawn K times larger
SCALE_MULT = 0.68  # smaller figure => text is relatively larger when the image is placed in the report


class Fig:
    """One diagram: title, subtitle, and shapes addressed by name (y grows downward)."""

    def __init__(self, w, h, title, subtitle=None, scale=0.1):
        scale = scale * SCALE_MULT
        self.fig = plt.figure(figsize=(w * scale, h * scale + 0.9))
        top = (h * scale) / (h * scale + 0.9)
        self.ax = self.fig.add_axes([0.01, 0.01, 0.98, top - 0.01])
        self.ax.set_xlim(0, w)
        self.ax.set_ylim(h, 0)
        self.ax.axis("off")
        _orig_text = self.ax.text

        def boosted(*a, **k):                      # make every label K times larger
            k["fontsize"] = k.get("fontsize", 10) * K
            return _orig_text(*a, **k)
        self.ax.text = boosted
        self.fig.text(0.5, 0.985, title, ha="center", va="top", fontsize=14.5, fontweight="bold", color=NAVY)
        if subtitle:
            self.fig.text(0.5, 0.985 - 0.045 * (9 / (h * scale + 0.9)) - 0.012, subtitle, ha="center", va="top",
                          fontsize=10.5, color="#64748B")
        self.n = {}

    # ---- shapes -------------------------------------------------------
    def box(self, name, cx, cy, w, h, text, color=NAVY, header=None, fs=8.6, align="center"):
        self.n[name] = (cx, cy, w, h)
        x0, y0 = cx - w / 2, cy - h / 2
        self.ax.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle="round,pad=0,rounding_size=1.8",
                                         fc=FILL[color], ec=color, lw=1.8))
        body_cy = cy
        if header:
            hh = 6.2
            self.ax.add_patch(FancyBboxPatch((x0, y0), w, hh, boxstyle="round,pad=0,rounding_size=1.8", fc=color, ec=color, lw=1.8))
            self.ax.add_patch(Rectangle((x0, y0 + hh - 2.2), w, 2.2, fc=color, ec=color, lw=0))
            self.ax.text(cx, y0 + hh / 2 + 0.1, header, ha="center", va="center", fontsize=fs + 0.6,
                         fontweight="bold", color="white")
            body_cy = (y0 + hh + y0 + h) / 2
        self.ax.text(cx if align == "center" else x0 + 2, body_cy, text, ha=align, va="center", fontsize=fs,
                     color=TEXT, linespacing=1.35)

    def diamond(self, name, cx, cy, w, h, text, color=ORANGE, fs=8.6):
        self.n[name] = (cx, cy, w, h)
        self.ax.add_patch(Polygon([(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)],
                                  fc=FILL[color], ec=color, lw=1.8))
        self.ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, fontweight="bold", color=TEXT, linespacing=1.3)

    def oval(self, name, cx, cy, w, h, text, color=NAVY, fs=8.4):
        self.n[name] = (cx, cy, w, h)
        self.ax.add_patch(Ellipse((cx, cy), w, h, fc=FILL[color], ec=color, lw=1.9))
        self.ax.text(cx, cy, text, ha="center", va="center", fontsize=fs, fontweight="bold", color=TEXT, linespacing=1.3)

    def pt(self, name, side):
        cx, cy, w, h = self.n[name]
        return {"t": (cx, cy - h / 2), "b": (cx, cy + h / 2), "l": (cx - w / 2, cy), "r": (cx + w / 2, cy)}[side]

    def edge(self, pts, color=NAVY, label=None, lpos=None, dashed=False, fs=8.2, lw=1.7):
        ls = (0, (4, 3)) if dashed else "-"
        for a, b in zip(pts[:-2], pts[1:-1]):
            self.ax.plot([a[0], b[0]], [a[1], b[1]], color=color, lw=lw, ls=ls, solid_capstyle="round")
        self.ax.annotate("", xy=pts[-1], xytext=pts[-2],
                         arrowprops=dict(arrowstyle="-|>", color=color, lw=lw, ls=ls, shrinkA=0, shrinkB=0, mutation_scale=13))
        if label:
            x, y = lpos if lpos else ((pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2)
            self.ax.text(x, y, label, fontsize=fs, fontweight="bold", color=color, ha="center", va="center",
                         bbox=dict(fc="white", ec="none", pad=0.8))

    def down(self, a, b, color=NAVY, label=None, lpos=None):
        self.edge([self.pt(a, "b"), self.pt(b, "t")], color, label, lpos)

    def save(self, name):
        self.fig.savefig(OUT / name, dpi=200, facecolor="white")
        plt.close(self.fig)
        print("wrote", name)


# =============================================================== 1. use-case diagram
def use_case():
    f = Fig(138, 82, "UML Use-Case Diagram - Graph Colouring Problem Solver",
            "What the end user and the evaluator can do")
    ax = f.ax
    ax.add_patch(FancyBboxPatch((25, 3), 88, 77, boxstyle="round,pad=0,rounding_size=2", fc="#F8FAFC", ec=NAVY, lw=2.2))
    ax.text(69, 9, "Graph Colouring Problem Solver", ha="center", fontsize=10.5, fontweight="bold", color=NAVY)
    LX, RX, LW, RW, OH = 47, 93, 40, 36, 11.5
    f.oval("uc1", LX, 22, LW, OH, "UC1: Load or Create\nGraph", NAVY, fs=9)
    f.oval("uc2", RX, 22, RW, OH, "UC2: Validate Graph\nand Compute Bounds", TEAL, fs=9)
    f.oval("uc3", LX, 35, LW, OH, "UC3: Configure Solver\nand Parameters", ORANGE, fs=9)
    f.oval("uc4", LX, 48, LW, OH, "UC4: Run Solver(s)\nBT, GA, MA or Compare", ORANGE, fs=9)
    f.oval("uc5", LX, 61, LW, OH, "UC5: Inspect Graph\nand Execution Log", NAVY, fs=9)
    f.oval("uc6", LX, 74, LW, OH, "UC6: Compare and Analyse\nConvergence", GREEN, fs=9)
    f.oval("uc8", RX, 48, RW, OH, "UC8: Run Tests\nand Benchmarks", GREEN, fs=9)
    f.oval("uc7", RX, 67, RW, OH, "UC7: Export\nPNG and CSV", TEAL, fs=9)
    f.edge([f.pt("uc1", "r"), f.pt("uc2", "l")], TEAL, None, dashed=True)
    ax.text(70, 15.5, "<<include>>", fontsize=8.6, fontweight="bold", color=TEAL, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.8))
    f.edge([f.pt("uc4", "r"), (70, 48), (70, 30), (80.5, 26.5)], ORANGE, None, dashed=True)
    ax.text(70, 39, "<<include>>", fontsize=8.6, fontweight="bold", color=ORANGE, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.8))
    f.edge([(77, 64.5), f.pt("uc5", "r")], GRAY, None, dashed=True)
    f.edge([(78, 70), f.pt("uc6", "r")], GRAY, None, dashed=True)
    ax.text(71.5, 58.3, "<<extend>>", fontsize=8.6, fontweight="bold", color=GRAY, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.8))
    ax.text(71.5, 77.6, "<<extend>>", fontsize=8.6, fontweight="bold", color=GRAY, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.8))

    def actor(x, y, label, color):
        ax.add_patch(plt.Circle((x, y - 7), 2.2, fc="white", ec=color, lw=2))
        for a_, b_ in (((x, y - 4.8), (x, y + 3)), ((x - 4, y - 2), (x + 4, y - 2)),
                       ((x, y + 3), (x - 3.5, y + 9)), ((x, y + 3), (x + 3.5, y + 9))):
            ax.plot([a_[0], b_[0]], [a_[1], b_[1]], color=color, lw=2)
        ax.text(x, y + 18, label, ha="center", fontsize=9.6, fontweight="bold", color=color, linespacing=1.3)

    actor(10, 48, "End User", NAVY)
    actor(126, 48, "Evaluator /\nDeveloper", TEAL)
    for k in ("uc1", "uc3", "uc4", "uc5", "uc6"):
        ax.plot([16, f.pt(k, "l")[0]], [48, f.pt(k, "l")[1]], color=NAVY, lw=1.6)
    for k in ("uc2", "uc8", "uc7"):
        ax.plot([120, f.pt(k, "r")[0]], [48, f.pt(k, "r")[1]], color=TEAL, lw=1.6)
    f.save("use_case_diagram.png")


# =============================================================== 2. system architecture
def architecture():
    f = Fig(124, 104, "System Architecture - Graph Colouring Problem Solver",
            "Solvers and tools communicate only through shared contracts")
    f.box("model", 62, 13, 116, 15, "Graph  |  Parsers  |  Presets  |  Random G(n,p)  |  Bounds (clique lower, greedy upper)",
          NAVY, "Core Graph Model  (graph_model.py, common.py)", fs=9.6)
    f.box("bt", 19, 40, 36, 22, "Degree ordering\nSymmetry breaking\nTimeout + greedy fallback", NAVY, "Backtracking", fs=9.6)
    f.box("ga", 62, 40, 36, 22, "Fitness and selection\nCrossover and mutation\nElitism + k-loop", ORANGE, "Genetic Algorithm", fs=9.6)
    f.box("ma", 105, 40, 36, 22, "Reuses GA operators\nHill-climbing\nlocal search", GREEN, "Memetic Algorithm", fs=9.6)
    f.edge([f.pt("ga", "r"), f.pt("ma", "l")], ORANGE, "reuses", lpos=(83.5, 36.2))
    for k in ("bt", "ga", "ma"):
        x = f.pt(k, "t")[0]
        f.edge([(x, f.pt("model", "b")[1]), (x, f.pt(k, "t")[1])], NAVY)
    f.box("contract", 62, 63, 100, 15, "algorithm | success | colouring | k_used | conflicts | time_ms\niterations | backtracks | history | log | timed_out",
          TEAL, "Shared Result Contract", fs=9)
    for k in ("bt", "ga", "ma"):
        x = f.pt(k, "b")[0]
        f.edge([(x, f.pt(k, "b")[1]), (x, f.pt("contract", "t")[1])], GRAY)
    f.box("ver", 34, 91, 50, 22, "Honesty checks\nMulti-seed benchmarks\nCSV and PNG results", TEAL, "Verification and Benchmarks", fs=9.6)
    f.box("ui", 90, 91, 50, 22, "Graph input and parameters\nColoured graph and convergence\nComparison, log and export", NAVY, "Web UI  (app.py)", fs=9.6)
    f.edge([(34, f.pt("contract", "b")[1]), (34, f.pt("ver", "t")[1])], TEAL)
    f.edge([(90, f.pt("contract", "b")[1]), (90, f.pt("ui", "t")[1])], TEAL)
    f.save("system_architecture.png")


# =============================================================== 3. workflow
def workflow():
    f = Fig(143, 78, "End-to-End Workflow", "From graph input to verified results")
    f.box("s1", 17, 20, 28, 27, "Presets\nManual text\nRandom G(n,p)\nFile upload", NAVY, "1. Graph Input", fs=9.8)
    f.box("s2", 52, 20, 28, 27, "Check the graph\nReject bad input\nCompute bounds", TEAL, "2. Validation", fs=9.8)
    f.box("s3", 87, 20, 30, 27, "Backtracking\nGA and MA\nTimed run", ORANGE, "3. Solving", fs=9.8)
    f.box("s4", 124, 20, 28, 27, "Check colouring\nCheck all vertices\n(benchmarks, tests)", GREEN, "4. Honesty Audit", fs=9.8)
    f.edge([f.pt("s1", "r"), f.pt("s2", "l")], NAVY)
    f.edge([f.pt("s2", "r"), f.pt("s3", "l")], TEAL)
    f.edge([f.pt("s3", "r"), f.pt("s4", "l")], ORANGE, "batch", lpos=(106, 16.2))
    f.box("guard", 52, 62, 28, 19, "Clear error\nmessage", RED, "Invalid Input", fs=9.8)
    f.box("ui", 87, 62, 30, 19, "Graph, curves,\ncomparison, log", NAVY, "5a. UI Output", fs=9.8)
    f.box("art", 124, 62, 28, 19, "CSV tables\nPlots", GREEN, "5b. Benchmarks", fs=9.8)
    f.down("s2", "guard", RED, "error", (52, 44))
    f.down("s3", "ui", NAVY, "interactive", (87, 44))
    f.down("s4", "art", GREEN, "verified", (124, 44))
    f.save("workflow_diagram.png")


# =============================================================== 4. backtracking flowchart
def backtracking():
    Y = dict(A=10, B=29, P=48, V=68, C=88, T=108, S=128, G=148)
    f = Fig(140, 160, "Backtracking Search Flowchart", "Degree ordering, symmetry breaking, pruning and timeout guard", scale=0.095)
    X, RX, LX = 68, 112, 24
    f.box("A", X, Y["A"], 66, 15, "Start\nCompute bounds, order vertices\nk = lower bound", NAVY, fs=10)
    f.box("B", X, Y["B"], 52, 9, "Search with k colours", TEAL, fs=10)
    f.diamond("P", X, Y["P"], 44, 16, "All vertices\ncoloured?", GREEN, fs=10)
    f.box("SUCC", RX, Y["P"], 32, 13, "Optimal colouring\nχ = k", GREEN, fs=10)
    f.box("V", X, Y["V"], 56, 12, "Pick next vertex\nAllowed colours (symmetry)", NAVY, fs=10)
    f.diamond("C", X, Y["C"], 44, 16, "Colour\nleft?", ORANGE, fs=10)
    f.box("BK", LX, Y["C"], 32, 12, "Dead end\nBacktrack", GRAY, fs=10)
    f.diamond("T", X, Y["T"], 44, 16, "Time\nup?", ORANGE, fs=10)
    f.box("TO", RX, Y["T"], 32, 13, "Timeout\nGreedy colouring", RED, fs=10)
    f.diamond("S", X, Y["S"], 44, 16, "Colour\nsafe?", GREEN, fs=10)
    f.box("R", RX, Y["S"], 32, 12, "Reject colour\nTry next", GRAY, fs=10)
    f.box("G", X, Y["G"], 50, 12, "Assign colour\nGo to next vertex", NAVY, fs=10)
    lab = lambda x, y, t, c: f.ax.text(x, y, t, fontsize=9.4, fontweight="bold", color=c, ha="center", va="center",
                                       bbox=dict(fc="white", ec="none", pad=0.8))
    f.down("A", "B", NAVY)
    f.down("B", "P", NAVY)
    f.edge([f.pt("P", "r"), f.pt("SUCC", "l")], GREEN, "Yes", lpos=(X + 25, Y["P"] - 2.6))
    f.down("P", "V", NAVY, "No", (X + 3.5, (Y["P"] + 8 + Y["V"] - 6) / 2))
    f.down("V", "C", NAVY)
    f.down("C", "T", GREEN, "Yes", (X + 3.5, (Y["C"] + 8 + Y["T"] - 8) / 2))
    f.edge([f.pt("C", "l"), f.pt("BK", "r")], GRAY, "No", lpos=(X - 25, Y["C"] - 2.6))
    f.down("T", "S", NAVY, "No", (X + 3.5, (Y["T"] + 8 + Y["S"] - 8) / 2))
    f.edge([f.pt("T", "r"), f.pt("TO", "l")], RED, "Yes", lpos=(X + 25, Y["T"] - 2.6))
    f.edge([f.pt("S", "r"), f.pt("R", "l")], GRAY, "No", lpos=(X + 25, Y["S"] - 2.6))
    f.down("S", "G", GREEN, "Yes", (X + 3.5, (Y["S"] + 8 + Y["G"] - 6) / 2))
    f.edge([f.pt("R", "r"), (132, Y["S"]), (132, Y["C"]), f.pt("C", "r")], GRAY)
    ytop = (Y["B"] + 4.5 + Y["P"] - 8) / 2
    f.edge([f.pt("G", "r"), (137, Y["G"]), (137, ytop), (X, ytop), f.pt("P", "t")], NAVY)
    lab(118, ytop, "next vertex", NAVY)
    ymid = (Y["V"] + 6 + Y["C"] - 8) / 2
    f.edge([(LX, f.pt("BK", "t")[1]), (LX, ymid), (X, ymid), f.pt("C", "t")], GRAY)
    lab(LX, ymid - 6.5, "previous\nvertex", GRAY)
    f.edge([f.pt("BK", "l"), (4, Y["C"]), (4, Y["B"]), f.pt("B", "l")], TEAL)
    lab(22, Y["B"] - 4.2, "first vertex: k + 1", TEAL)
    f.save("flowchart_backtracking.png")


# =============================================================== 5. GA vs MA flowchart
def ga_vs_ma():
    f = Fig(112, 124, "Genetic vs. Memetic Algorithm Flowchart",
            "Same evolutionary loop - the Memetic Algorithm adds local search", scale=0.1)
    f.box("top", 56, 9, 80, 13, "For each k (lower to upper bound)\nCreate random population", NAVY, fs=10)
    f.box("eval", 32, 33, 46, 12, "Evaluate fitness\nand sort", ORANGE, fs=10)
    f.box("ma0", 84, 33, 40, 19, "Local search on\ninitial population", GREEN, "MA only", fs=10)
    f.edge([(32, f.pt("top", "b")[1]), f.pt("eval", "t")], ORANGE, "GA", lpos=(37, 20.5))
    f.edge([(84, f.pt("top", "b")[1]), f.pt("ma0", "t")], GREEN, "MA", lpos=(89, 20.5))
    f.edge([f.pt("ma0", "l"), f.pt("eval", "r")], GREEN)
    f.diamond("dec", 32, 56, 46, 16, "Solved or\nstop criteria?", TEAL, fs=10)
    f.box("exit", 84, 56, 40, 12, "Next k or\nreturn result", NAVY, fs=10)
    f.edge([f.pt("dec", "r"), f.pt("exit", "l")], NAVY, "Yes", lpos=(59.5, 52.6))
    f.down("eval", "dec", ORANGE)
    f.box("var", 32, 86, 46, 30, "Elitism\nSelection\nCrossover\nMutation", ORANGE, "GA operators", fs=10)
    f.box("ls", 84, 86, 40, 30, "Local search\n(hill-climbing)\non offspring", GREEN, "MA only", fs=10)
    f.down("dec", "var", NAVY, "No", (36, 68.6))
    f.edge([f.pt("var", "r"), f.pt("ls", "l")], GREEN, "MA", lpos=(58.2, 83.2))
    f.box("next", 58, 116, 88, 10, "Next generation", GRAY, fs=10)
    f.edge([(32, f.pt("var", "b")[1]), (32, f.pt("next", "t")[1])], ORANGE, "GA", lpos=(27, 106.5))
    f.edge([(84, f.pt("ls", "b")[1]), (84, f.pt("next", "t")[1])], GREEN, "MA", lpos=(89, 106.5))
    f.edge([f.pt("next", "l"), (4, 116), (4, 33), f.pt("eval", "l")], GRAY)
    f.save("flowchart_ga_vs_ma.png")


if __name__ == "__main__":
    use_case()
    architecture()
    workflow()
    backtracking()
    ga_vs_ma()
