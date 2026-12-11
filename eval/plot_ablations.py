"""Generate high-DPI Matplotlib ablation charts directly from eval/results/0*.json."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

RESULTS_DIR = Path("eval/results")
OUT_DIR = Path("docs/images")

SHORT_LABELS = {
    "01_baseline_dense": "P1: Baseline\nDense",
    "02_hybrid_rrf": "P2: +Hybrid\nRRF",
    "03_reranker": "P3: +Local\nReranker",
    "04_crag_tavily": "P4: +CRAG\n& Tavily",
    "05_full_stack_hyde_reflect": "P5: +HyDE &\nSelf-Reflect",
}


def main() -> None:
    files = sorted(RESULTS_DIR.glob("0*.json"))
    if not files:
        raise FileNotFoundError("No eval/results/0*.json files found. Run eval.run_ablation first.")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    reports = [json.loads(f.read_text(encoding="utf-8")) for f in files]

    labels = [SHORT_LABELS.get(r["profile"], r["profile"]) for r in reports]
    faith = [r["aggregate"]["faithfulness"] for r in reports]
    prec = [r["aggregate"]["context_precision"] for r in reports]
    rec = [r["aggregate"]["context_recall"] for r in reports]
    rel = [r["aggregate"]["answer_relevancy"] for r in reports]
    lat = [r.get("avg_latency_ms", 0.0) / 1000.0 for r in reports]
    comp = [round((f + p + r_ + a) / 4.0, 3) for f, p, r_, a in zip(faith, prec, rec, rel)]
    n_eval = reports[0]["aggregate"].get("evaluated", 0)
    winner_idx = int(np.argmax(comp))

    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["font.size"] = 10
    plt.rcParams["axes.edgecolor"] = "#cbd5e1"
    plt.rcParams["axes.linewidth"] = 0.8

    # --- Chart 1: Grouped Bar Chart of 4 RAGAS Metrics ---
    fig, ax = plt.subplots(figsize=(8.2, 4.6), dpi=220, constrained_layout=True)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    x = np.arange(len(labels))
    w = 0.19
    b1 = ax.bar(x - 1.5 * w, faith, w, label="Faithfulness", color="#0f2942")
    b2 = ax.bar(x - 0.5 * w, prec, w, label="Context Precision", color="#0d9488")
    b3 = ax.bar(x + 0.5 * w, rec, w, label="Context Recall", color="#3b82f6")
    b4 = ax.bar(x + 1.5 * w, rel, w, label="Answer Relevancy", color="#d97706")

    ax.axvspan(winner_idx - 0.45, winner_idx + 0.45, color="#ccfbf1", alpha=0.4, zorder=0)

    for bars in (b1, b2, b3, b4):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h + 0.012,
                f"{h:.2f}",
                ha="center",
                va="bottom",
                fontsize=7.5,
                fontweight="bold",
                color="#1e293b",
            )

    ax.set_ylim(0.50, 1.08)
    ax.set_ylabel("Score (0.0 - 1.0)", fontweight="bold", color="#0f2942")
    ax.set_title(
        f"Progressive 5-Profile RAG Ablation Metrics (n={n_eval}, Cross-Family Judge)",
        fontweight="bold",
        color="#0f2942",
        pad=12,
    )
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9.2, color="#1e293b")
    ax.yaxis.grid(True, linestyle="--", alpha=0.45, color="#94a3b8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    ax.annotate(
        f"Pareto-Optimal Winner\n(Composite {comp[winner_idx]:.3f})",
        xy=(winner_idx, max(faith[winner_idx], rel[winner_idx]) + 0.01),
        xytext=(max(0.5, winner_idx - 1.35), 1.025),
        fontsize=8.5,
        fontweight="bold",
        color="#0f766e",
        arrowprops=dict(arrowstyle="->", color="#0f766e", lw=1.2),
    )

    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, frameon=False, fontsize=9.2)
    out1 = OUT_DIR / "ablation_metrics.png"
    fig.savefig(out1, dpi=220, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)

    # --- Chart 2: Quality vs. Latency Pareto Frontier ---
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=220, constrained_layout=True)
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    ax.plot(lat, comp, linestyle="--", color="#94a3b8", linewidth=1.3, zorder=1)
    ax.plot(
        [lat[0], lat[winner_idx]],
        [comp[0], comp[winner_idx]],
        linestyle="-",
        color="#0d9488",
        linewidth=2.2,
        label="Pareto Frontier (Baseline -> Winner)",
        zorder=2,
    )

    for i in range(len(reports)):
        col = "#0d9488" if i == winner_idx else ("#0f2942" if i == 0 else ("#d97706" if i == len(reports) - 1 else "#64748b"))
        size = 155 if i == winner_idx else 95
        ax.scatter(lat[i], comp[i], s=size, color=col, edgecolor="#ffffff", linewidth=1.5, zorder=3)
        short = labels[i].replace("\n", " ")
        dx = -12.5 if i == len(reports) - 1 else 1.6
        dy = -0.028 if i in (1, 2, len(reports) - 1) else 0.010
        ax.annotate(
            f"{short}\n({lat[i]:.2f}s, {comp[i]:.3f})",
            xy=(lat[i], comp[i]),
            xytext=(lat[i] + dx, comp[i] + dy),
            fontsize=8.4,
            fontweight="bold" if i in (0, winner_idx, len(reports) - 1) else "normal",
            color=col,
            arrowprops=dict(arrowstyle="->", color=col, lw=0.9, shrinkA=2, shrinkB=5),
        )

    ax.set_xlim(-1.0, max(lat) + 6.0)
    ax.set_ylim(min(comp) - 0.05, max(comp) + 0.05)
    ax.set_xlabel("Average End-to-End Latency (seconds)", fontweight="bold", color="#0f2942")
    ax.set_ylabel("Mean Composite RAGAS Score", fontweight="bold", color="#0f2942")
    ax.set_title("Quality vs. Latency Pareto Frontier Across 5 Ablation Profiles", fontweight="bold", color="#0f2942", pad=10)
    ax.grid(True, linestyle="--", alpha=0.45, color="#94a3b8")
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower right", frameon=True, facecolor="#f8fafc", edgecolor="#cbd5e1", fontsize=9)

    out2 = OUT_DIR / "pareto_frontier.png"
    fig.savefig(out2, dpi=220, bbox_inches="tight", facecolor="#ffffff")
    plt.close(fig)

    print(f"Saved: {out1} and {out2}")


if __name__ == "__main__":
    main()
