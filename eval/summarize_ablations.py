"""Generate a portfolio-ready Markdown comparison table across all saved ablation JSON reports."""

from __future__ import annotations

import json
from pathlib import Path

RESULTS_DIR = Path("eval/results")
SUMMARY_PATH = RESULTS_DIR / "ablation_summary.md"


def main() -> None:
    files = sorted(RESULTS_DIR.glob("0*.json"))
    if not files:
        print("No ablation result files found in eval/results/0*.json")
        return

    reports = [json.loads(f.read_text(encoding="utf-8")) for f in files]
    base_agg = reports[0]["aggregate"]

    lines = [
        "# Progressive RAG Ablation Results (Cross-Family EDD)",
        "",
        f"- **Generator:** `{reports[0].get('generator_model', 'unknown')}`",
        f"- **Independent Judge:** `{reports[0].get('judge_model', 'unknown')}` (Groq)",
        f"- **Dataset:** `eval/golden_dataset.json` ({base_agg.get('evaluated', 0)} questions)",
        "",
        "| Profile | Faithfulness | Context Precision | Context Recall | Answer Relevancy | Source Overlap | Avg Latency (s) | Delta Faithfulness |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]

    for r in reports:
        a = r["aggregate"]
        delta_f = a["faithfulness"] - base_agg["faithfulness"]
        sign = "+" if delta_f >= 0 else ""
        lines.append(
            f"| `{r['profile']}` | {a['faithfulness']:.3f} | {a['context_precision']:.3f} | "
            f"{a['context_recall']:.3f} | {a['answer_relevancy']:.3f} | "
            f"{r.get('avg_source_overlap', 0.0):.3f} | {r.get('avg_latency_ms', 0.0) / 1000:.2f} | "
            f"{sign}{delta_f:.3f} |"
        )

    md = "\n".join(lines) + "\n"
    SUMMARY_PATH.write_text(md, encoding="utf-8")
    print(md)
    print(f"Saved summary to {SUMMARY_PATH}")


if __name__ == "__main__":
    main()
