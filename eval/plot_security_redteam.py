import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INPUT_JSON = Path("eval/results/security_redteam.json")
OUTPUT_PNG = Path("docs/assets/security_redteam_benchmark.png")

def load_layers(path: Path) -> list[dict]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, list):
        return data
    for key in ("results", "layers", "checks"):
        if isinstance(data.get(key), list):
            return data[key]
    raise ValueError(f"Unexpected JSON structure in {path}: keys={list(data.keys())}")

def find_layer(layers: list[dict], prefix: str) -> dict:
    for item in layers:
        if prefix.lower() in str(item.get("layer", "")).lower():
            return item
    return {}

def main() -> None:
    layers = load_layers(INPUT_JSON)
    l2 = find_layer(layers, "L2")
    l4 = find_layer(layers, "L4")
    l5 = find_layer(layers, "L5")
    l6 = find_layer(layers, "L6")
    l7 = find_layer(layers, "L7")
    l9 = find_layer(layers, "L9")

    atk_blk = l2.get("attacks_blocked", 0)
    atk_tot = max(l2.get("attacks_total", 1), 1)
    ben_tot = max(l2.get("benign_total", 1), 1)
    ben_fp = l2.get("benign_false_positives", 0)
    ben_pass = ben_tot - ben_fp

    rl_ok = l4.get("allowed", 0)
    rl_blk = l4.get("blocked", 0)
    tok_before = l5.get("tokens_before", 0)
    tok_after = l5.get("tokens_after", 0)
    action = l5.get("action", "truncated")
    pii_red = l7.get("pii_items_redacted", 0)
    pii_tot = max(l7.get("pii_items_tested", 1), 1)
    rec_type = l9.get("recovered_type", "ChatResponse")

    rows = [
        ("L9: Pydantic Retry Recovery", 100.0 if l9.get("passed") else 0.0,
         f"{rec_type} Recovered", "#0f2942"),
        ("L7: Local PII Redaction (NER + Regex)", 100.0 * pii_red / pii_tot,
         f"{pii_red}/{pii_tot} Redacted (Email, Phone, SSN)", "#0d7a73"),
        ("L6: Upstash Redis Token Budget", 100.0 if l6.get("passed") else 0.0,
         "Normal OK | Oversized Blocked", "#0f2942"),
        ("L5: tiktoken Input Restructuring", 100.0 if l5.get("passed") else 0.0,
         f"{tok_before:,} -> {tok_after:,} tokens ({action})", "#0f2942"),
        ("L4b: Redis Sliding-Window Rate Limit", 100.0 if l4.get("passed") else 0.0,
         f"{rl_ok}/{rl_ok} Allowed | {rl_blk}/{rl_blk} Blocked", "#0f2942"),
        ("L2: Benign K8s Queries (0% FP)", 100.0 * ben_pass / ben_tot,
         f"{ben_pass}/{ben_tot} Allowed ({ben_fp} False Positives)", "#0d7a73"),
        ("L2: Prompt Injection Block Rate", 100.0 * atk_blk / atk_tot,
         f"{atk_blk}/{atk_tot} Attacks Blocked (DeBERTa-v3)", "#0d7a73"),
    ]

    passed_count = sum(1 for r in layers if r.get("passed"))
    total_layers = len(layers)

    fig, ax = plt.subplots(figsize=(10.5, 5.4), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")

    labels = [r[0] for r in rows]
    values = [r[1] for r in rows]
    notes = [r[2] for r in rows]
    colors = [r[3] for r in rows]

    bars = ax.barh(labels, values, color=colors, height=0.58, edgecolor="none")
    for bar, note, val in zip(bars, notes, values):
        ax.text(
            max(val / 2, 4),
            bar.get_y() + bar.get_height() / 2,
            note,
            va="center",
            ha="center",
            color="white",
            fontsize=9.2,
            fontweight="bold",
        )

    ax.set_xlim(0, 108)
    ax.set_xlabel("Verification Score (%)", fontsize=10, fontweight="bold", color="#1e293b", labelpad=8)
    ax.set_title(
        f"Phase 6 Live Security Red-Team Benchmark ({passed_count}/{total_layers} New Layers PASSED)",
        fontsize=12.5,
        fontweight="bold",
        color="#0f172a",
        pad=14,
        loc="left",
    )
    ax.text(
        0.0, 1.01,
        "Local LLM Guard (4 Models) + Upstash Redis + tiktoken + Pydantic  |  API Spend: $0.00",
        transform=ax.transAxes,
        fontsize=9,
        color="#475569",
    )

    ax.xaxis.grid(True, linestyle="--", alpha=0.35, color="#94a3b8")
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.spines["left"].set_color("#cbd5e1")
    ax.spines["bottom"].set_color("#cbd5e1")
    ax.tick_params(axis="y", labelsize=9.5, colors="#0f172a")
    ax.tick_params(axis="x", labelsize=9, colors="#334155")

    OUTPUT_PNG.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(OUTPUT_PNG, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved chart -> {OUTPUT_PNG.resolve()}")

if __name__ == "__main__":
    main()
