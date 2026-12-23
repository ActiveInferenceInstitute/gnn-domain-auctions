"""Generate the graphical abstract, frontmatter plates and figure registry offline."""
from __future__ import annotations

import json
import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "docs/manuscript/figures"
OUT = ROOT / "output/figures"
INK, TEAL, ORANGE, GREY, LIGHT = "#102942", "#00655e", "#b84f1b", "#5d7079", "#e8f0ef"
FAMS = ("additive", "complements", "substitutes")
POLS = ("random", "uncertainty", "regret")


def load():
    return json.loads((ROOT / "data/measurements.json").read_text(encoding="utf-8"))["evidence"]["analysis.json"]


def clean(ax):
    ax.set_facecolor("white")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color("#b7c6cc")
    ax.tick_params(colors=INK, labelsize=9)


def box(ax, x, y, w, h, text, fc=LIGHT, ec=TEAL, fs=10, color=INK, weight="normal"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.012,rounding_size=0.02",
                                linewidth=1.4, edgecolor=ec, facecolor=fc, transform=ax.transAxes))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=color, weight=weight, transform=ax.transAxes)


def arrow(ax, xy1, xy2, color=TEAL):
    ax.add_patch(FancyArrowPatch(xy1, xy2, arrowstyle="-|>", mutation_scale=15, color=color,
                                 linewidth=1.8, transform=ax.transAxes))


def gap(a, fam, pol, q="4"):
    return a["families"][fam]["policies"][pol]["mean_welfare_gap_by_budget"][q]


def cover(a):
    fig = plt.figure(figsize=(13.2, 8.0), facecolor="white")
    gs = fig.add_gridspec(2, 2, height_ratios=[1.2, 1.0], width_ratios=[1.15, 1.0],
                          left=0.04, right=0.97, top=0.90, bottom=0.10, hspace=0.28, wspace=0.16)
    ax = fig.add_subplot(gs[0, 0]); ax.axis("off")
    ax.text(0.0, 1.16, "AUCTIONS AND PREFERENCE DISCOVERY", transform=ax.transAxes, fontsize=10, color=TEAL, weight="bold")
    ax.text(0.0, 0.98, "How many bundle\nvaluations must a\nmarket ask for?", transform=ax.transAxes,
            fontsize=24, color=INK, weight="bold", va="top", linespacing=1.12)
    ax.text(0.0, 0.50, "Three indivisible goods, two bidders and seven bundles per bidder.\n"
            "An exact oracle scores random, uncertainty-directed and regret-directed\n"
            "truthful bundle queries across three valuation families.",
            transform=ax.transAxes, fontsize=10.5, color=GREY, va="top")
    box(ax, 0.02, 0.05, 0.27, 0.24, "Goods {A, B, C}\n2 bidders\n7 bundles each", fs=9.5)
    box(ax, 0.36, 0.05, 0.25, 0.24, "Exact oracle\n8 splits\nvs 27 assignments", fc="#fff4ec", ec=ORANGE, fs=9.5)
    box(ax, 0.68, 0.05, 0.28, 0.24, "Truthful query\nreveals one sealed\nvaluations cell", fs=9.5)
    arrow(ax, (0.29, 0.17), (0.36, 0.17))
    arrow(ax, (0.61, 0.17), (0.68, 0.17), color=ORANGE)
    ax = fig.add_subplot(gs[0, 1]); clean(ax)
    x = [0, 1, 2]
    width = 0.24
    for i, pol in enumerate(POLS):
        vals = [gap(a, f, pol) for f in FAMS]
        bars = ax.bar([xi + (i - 1) * width for xi in x], vals, width=width,
                      color=[GREY, TEAL, ORANGE][i], label=pol)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.4, f"{v:.1f}", ha="center", fontsize=7.5, color=INK)
    ax.set_xticks(x, ["Additive", "Complements", "Substitutes"])
    ax.set_ylabel("Mean welfare gap at q = 4", color=INK)
    ax.set_title("Four truthful queries: welfare gap", color=INK, fontsize=12, loc="left")
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax = fig.add_subplot(gs[1, 0]); clean(ax)
    labels = [f"{f}\n{p}" for f in FAMS for p in ("uncertainty", "regret")]
    vals = [gap(a, f, p) for f in FAMS for p in ("uncertainty", "regret")]
    chk = a["families"]["complements"]["paired"]["regret_minus_uncertainty"]["welfare_gap_at_budget_4"]
    bars = ax.barh(labels, vals, color=[TEAL, ORANGE] * 3)
    ax.set_xlabel("Mean welfare gap at q = 4", color=INK)
    ax.set_title("Trade-off visible under complements", color=INK, fontsize=11, loc="left")
    for bar, v in zip(bars, vals):
        ax.text(v + 0.25, bar.get_y() + bar.get_height() / 2, f"{v:.2f}", va="center", fontsize=8, color=INK)
    ax = fig.add_subplot(gs[1, 1]); ax.axis("off")
    box(ax, 0.0, 0.58, 1.0, 0.36,
        f"COMPLEMENTS at q = 4\nregret minus uncertainty {chk['mean_difference_left_minus_right']:+.2f}\n"
        f"95% CI [{chk['ci95_low']:+.2f}, {chk['ci95_high']:+.2f}]", fc="#fff1e8", ec=ORANGE, fs=9.6)
    box(ax, 0.0, 0.10, 0.48, 0.38, "GATE\n192 instances\noracle matches 192/192", fs=9.0)
    box(ax, 0.52, 0.10, 0.48, 0.38, "SCOPE\ntruthful queries only\nsynthetic valuations", fs=9.0)
    fig.text(0.04, 0.025, "GNN Research Study 23 - exact-oracle truthful-query pilot; no incentive-compatibility or empirical auction claim.",
             fontsize=8.5, color=GREY)
    fig.savefig(FIG / "cover.png", dpi=150, facecolor="white")
    plt.close(fig)


def design(a, p):
    fig, ax = plt.subplots(figsize=(12.0, 6.8), facecolor="white"); ax.axis("off")
    ax.text(0.0, 1.05, "Design at a glance", transform=ax.transAxes, fontsize=20, weight="bold", color=INK)
    box(ax, 0.02, 0.56, 0.29, 0.32,
        "INSTANCES\n3 goods; 2 bidders\n7 nonempty bundles each\n64 seeded instances/family\nadditive / complements / substitutes", fs=9.3)
    box(ax, 0.36, 0.56, 0.29, 0.32,
        "EXACT ORACLE\nenumerate 8 splits\ncross-check 27 assignments\nwelfare gap >= 0\ntolerance max(1, 2% oracle)", fs=9.3)
    box(ax, 0.70, 0.56, 0.28, 0.32,
        "TRUTHFUL QUERIES\n14 sealed cells\nrandom / uncertainty / regret\nbudgets 0, 2, 4, 6, 8, 10, 12, 14\npaired instances", fs=9.3)
    arrow(ax, (0.315, 0.72), (0.355, 0.72))
    arrow(ax, (0.655, 0.72), (0.695, 0.72))
    box(ax, 0.02, 0.18, 0.46, 0.28,
        "GATES\nexact 8-split vs 27-assignment oracle\nfull revelation recovers exact split\nno duplicate query cells", fs=9.8)
    box(ax, 0.52, 0.18, 0.46, 0.28,
        "OUTCOMES\nwelfare gap at each budget\nqueries to tolerance / exact\npaired differences with 95% t CI\nper-family analysis", fs=9.8)
    fig.text(0.02, 0.04, f"Instances generated: {a['gate_checks']['instances_generated']}; per family: "
             f"{a['gate_checks']['instances_per_family']}; query budget: {p['scoring']['query_budget']}.",
             fontsize=9, color=GREY)
    fig.subplots_adjust(0, 0, 1, 1)
    fig.savefig(FIG / "design.png", dpi=150, facecolor="white"); plt.close(fig)


def results(a):
    fig, ax = plt.subplots(figsize=(12.0, 6.4), facecolor="white"); clean(ax)
    x = [0, 1, 2]; width = 0.24
    for i, pol in enumerate(POLS):
        vals = [gap(a, f, pol) for f in FAMS]
        bars = ax.bar([xi + (i - 1) * width for xi in x], vals, width=width,
                      color=[GREY, TEAL, ORANGE][i], label=pol)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2, v + 0.25, f"{v:.3f}", ha="center", fontsize=8, color=INK)
    ax.set_xticks(x, ["Additive", "Complements", "Substitutes"])
    ax.set_ylabel("Mean welfare gap at four queries", color=INK)
    ax.set_title("Welfare gap after four truthful bundle queries (64 paired instances per family)", color=INK, fontsize=12, loc="left")
    ax.legend(frameon=False, loc="upper left")
    fig.tight_layout(); fig.savefig(FIG / "results.png", dpi=150, facecolor="white"); plt.close(fig)


def sensitivity(a):
    fig, axes = plt.subplots(1, 3, figsize=(13.0, 5.6), facecolor="white")
    for ax, fam in zip(axes, FAMS):
        clean(ax)
        for pol, color in zip(POLS, [GREY, TEAL, ORANGE]):
            d = a["families"][fam]["policies"][pol]["mean_welfare_gap_by_budget"]
            budgets = sorted(int(k) for k in d)
            vals = [d[str(b)] for b in budgets]
            ax.plot(budgets, vals, marker="o", ms=4, lw=2, color=color, label=pol)
        ax.set_title(fam.capitalize(), color=INK, fontsize=12, loc="left")
        ax.set_xlabel("Truthful bundle queries", color=INK)
        if fam == "additive":
            ax.set_ylabel("Mean welfare gap", color=INK)
        ax.set_xlim(-0.3, 14.3)
    axes[0].legend(frameon=False, fontsize=8, loc="upper right")
    fig.suptitle("Welfare gap across query budgets", color=INK, fontsize=14, x=0.02, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(FIG / "sensitivity.png", dpi=150, facecolor="white"); plt.close(fig)


def checks(a):
    fig, ax = plt.subplots(figsize=(12.0, 6.4), facecolor="white"); ax.axis("off")
    g = a["gate_checks"]
    ax.text(0.0, 1.02, "Oracle and gate verification", transform=ax.transAxes, fontsize=18, weight="bold", color=INK)
    rows = [
        ("Instances generated", str(g["instances_generated"])),
        ("Instances per family", str(g["instances_per_family"])),
        ("Oracle independent 27-assignment match", str(g["oracle_independent_match"])),
        ("All policies full-revelation exact", str(g["all_policies_full_revelation_exact"])),
        ("All query paths unique", str(g["all_query_paths_unique"])),
        ("Truthful-query boundary", str(g["truthful_query_boundary"])),
    ]
    for i, (k, v) in enumerate(rows):
        y = 0.84 - i * 0.115
        ax.text(0.03, y, k, transform=ax.transAxes, fontsize=11, color=GREY)
        ax.text(0.70, y, v, transform=ax.transAxes, fontsize=11, color=TEAL, weight="bold")
        ax.plot([0.02, 0.72], [y - 0.045, y - 0.045], transform=ax.transAxes, color="#dde7e9", lw=0.8)
    box(ax, 0.76, 0.58, 0.22, 0.28,
        "ORACLE\n8 splits of 3 goods\nvs all 27 assignments\n192 / 192 agree", fc="#fff4ec", ec=ORANGE, fs=9.4)
    box(ax, 0.76, 0.18, 0.22, 0.28,
        "SCOPE\nno strategy model\nno incentive claim\nno field data", fs=9.4)
    fig.tight_layout(); fig.savefig(FIG / "checks.png", dpi=150, facecolor="white"); plt.close(fig)


def registry():
    entries = [
        ("design.png", "fig:design", "Design at a glance: three goods, two bidders and seven bundles per bidder; 64 seeded instances in each of additive, complements and substitutes families; exact 8-split oracle cross-checked against 27 assignments; and three truthful-query policies under a shared query budget."),
        ("results.png", "fig:results", "Welfare gap at four truthful bundle queries for random, uncertainty-directed and regret-directed elicitation across additive, complements and substitutes families; apart from the complements regret trade-off, value-directed policies reduce gap versus random."),
        ("sensitivity.png", "fig:sensitivity", "Mean welfare gap across query budgets 0 to 14 for each valuation family and policy; uncertainty-directed elicitation reaches near-zero gap earlier in complements and additive families, while all policies converge to exact revelation at full budget."),
        ("checks.png", "fig:checks", "Oracle and gate verification: all 192 instances match the independent 27-assignment oracle, every policy reaches exact split at full revelation, and query paths contain no duplicates."),
    ]
    records = [{"filename": f, "caption": c, "label": l, "metadata": {"alt_text": c}, "generated_by": "scripts/illustrate.py"}
               for f, l, c in entries]
    FIG.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
    (FIG / "figure_registry.json").write_text(json.dumps({"schema_version": "template-infrastructure-figure-registry-v1", "figures": records}, indent=2) + "\n", encoding="utf-8")
    for path in FIG.iterdir():
        if path.suffix in {".png", ".json"}:
            shutil.copyfile(path, OUT / path.name)


def main():
    FIG.mkdir(parents=True, exist_ok=True)
    ev = json.loads((ROOT / "data/measurements.json").read_text(encoding="utf-8"))["evidence"]
    a, p = ev["analysis.json"], ev["protocol.json"]
    cover(a); design(a, p); results(a); sensitivity(a); checks(a); registry()


if __name__ == "__main__":
    main()
