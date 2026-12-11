"""Progressive 5-profile RAG ablation harness (free-tier resilient & Streamlit-compatible)."""

from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from app.config import settings
from app.services.rag_service import run_rag_with_trace_no_cache
from eval.judge import CrossFamilyJudge

DATASET_PATH = Path("eval/golden_dataset.json")
RESULTS_DIR = Path("eval/results")

PROFILES: dict[str, dict[str, Any]] = {
    "01_baseline_dense": {
        "description": "Profile 1: Baseline Naive Dense-Only RAG",
        "flags": {
            "search_mode": "dense",
            "enable_hyde": False,
            "enable_rerank": False,
            "enable_crag": False,
            "enable_self_reflective": False,
            "top_k": 5,
        },
    },
    "02_hybrid_rrf": {
        "description": "Profile 2: + Hybrid Search (Dense + Sparse RRF)",
        "flags": {
            "search_mode": "hybrid",
            "enable_hyde": False,
            "enable_rerank": False,
            "enable_crag": False,
            "enable_self_reflective": False,
            "top_k": 5,
        },
    },
    "03_reranker": {
        "description": "Profile 3: + Local Cross-Encoder Reranking",
        "flags": {
            "search_mode": "hybrid",
            "enable_hyde": False,
            "enable_rerank": True,
            "enable_crag": False,
            "enable_self_reflective": False,
            "top_k": 5,
        },
    },
    "04_crag_tavily": {
        "description": "Profile 4: + CRAG Relevance Grading + Tavily Web Fallback",
        "flags": {
            "search_mode": "hybrid",
            "enable_hyde": False,
            "enable_rerank": True,
            "enable_crag": True,
            "enable_self_reflective": False,
            "top_k": 5,
        },
    },
    "05_full_stack_hyde_reflect": {
        "description": "Profile 5: + HyDE + Self-Reflection (Full Production Stack)",
        "flags": {
            "search_mode": "hybrid",
            "enable_hyde": True,
            "enable_rerank": True,
            "enable_crag": True,
            "enable_self_reflective": True,
            "top_k": 5,
        },
    },
}


def _normalize_source(src: str) -> str:
    s = str(src or "").strip()
    if s.startswith(("http://", "https://")):
        return s
    return os.path.basename(s.replace("\\", "/"))


def _compute_source_overlap(
    golden_sources: list[str],
    actual_sources: list[str],
    metadata: dict[str, Any] | None = None,
) -> float:
    norm_actual = {_normalize_source(s) for s in actual_sources if s}
    if not golden_sources:
        meta_str = json.dumps(metadata or {}).lower()
        used_web = any(s.startswith(("http://", "https://")) for s in norm_actual) or (
            "web" in meta_str or "tavily" in meta_str
        )
        return 1.0 if used_web else 0.0

    norm_golden = {_normalize_source(s) for s in golden_sources if s}
    hits = len(norm_golden & norm_actual)
    return round(hits / len(norm_golden), 4)


def _compute_aggregates(rows: list[dict[str, Any]]) -> tuple[dict[str, Any], float, float]:
    if not rows:
        return (
            {
                "faithfulness": 0.0,
                "context_precision": 0.0,
                "context_recall": 0.0,
                "answer_relevancy": 0.0,
                "evaluated": 0,
            },
            0.0,
            0.0,
        )

    n = len(rows)
    agg = {
        "faithfulness": round(sum(r["ragas_metrics"]["faithfulness"] for r in rows) / n, 4),
        "context_precision": round(sum(r["ragas_metrics"]["context_precision"] for r in rows) / n, 4),
        "context_recall": round(sum(r["ragas_metrics"]["context_recall"] for r in rows) / n, 4),
        "answer_relevancy": round(sum(r["ragas_metrics"]["answer_relevancy"] for r in rows) / n, 4),
        "evaluated": n,
    }
    avg_lat = round(sum(r.get("latency_ms", 0.0) for r in rows) / n, 1)
    avg_overlap = round(sum(r.get("source_overlap", 0.0) for r in rows) / n, 4)
    return agg, avg_lat, avg_overlap


def _run_rag_with_retry(question: str, flags: dict[str, Any], max_retries: int = 5):
    last_err: Exception | None = None
    for attempt in range(1, max_retries + 1):
        try:
            return run_rag_with_trace_no_cache(question, flags=flags)
        except Exception as exc:
            last_err = exc
            wait_s = min(45.0, 5.0 * attempt)
            print(f"    [rag retry {attempt}/{max_retries}] {type(exc).__name__}: {exc} -> sleeping {wait_s:.1f}s")
            time.sleep(wait_s)
    raise RuntimeError(f"RAG pipeline failed after {max_retries} retries: {last_err}")


def _save_report(
    out_path: Path,
    profile_name: str,
    profile_cfg: dict[str, Any],
    rows: list[dict[str, Any]],
    skipped: list[dict[str, Any]],
) -> None:
    agg, avg_lat, avg_overlap = _compute_aggregates(rows)
    payload = {
        "profile": profile_name,
        "description": profile_cfg["description"],
        "flags": profile_cfg["flags"],
        "generator_model": settings.llm_model_answer,
        "judge_model": settings.judge_model,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "avg_latency_ms": avg_lat,
        "avg_source_overlap": avg_overlap,
        "aggregate": agg,
        "rows": rows,
        "skipped": skipped,
    }
    out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run_profile(
    profile_name: str,
    dataset: list[dict[str, Any]],
    judge: CrossFamilyJudge,
    sleep_s: float,
    resume: bool,
) -> None:
    profile_cfg = PROFILES[profile_name]
    out_path = RESULTS_DIR / f"{profile_name}.json"

    rows: list[dict[str, Any]] = []
    skipped: list[dict[str, Any]] = []
    done_ids: set[str] = set()

    if resume and out_path.exists():
        existing = json.loads(out_path.read_text(encoding="utf-8"))
        rows = existing.get("rows", [])
        skipped = existing.get("skipped", [])
        done_ids = {r["id"] for r in rows}
        print(f"[resume] {profile_name}: skipping {len(done_ids)} already-evaluated questions.")

    print(f"\n=== Running {profile_name}: {profile_cfg['description']} ===")
    for idx, item in enumerate(dataset, start=1):
        qid = item["id"]
        if qid in done_ids:
            continue

        print(f"  [{idx}/{len(dataset)}] {qid} ({item['demonstrates_feature']}) ...", flush=True)
        t0 = time.perf_counter()
        try:
            response, chunks = _run_rag_with_retry(item["question"], profile_cfg["flags"])
            latency_ms = round((time.perf_counter() - t0) * 1000.0, 1)

            contexts = [c.text for c in chunks if getattr(c, "text", None)]
            chunk_sources = [_normalize_source(c.source) for c in chunks if getattr(c, "source", None)]
            resp_sources = [_normalize_source(s) for s in (response.sources or []) if s]
            actual_sources = list(dict.fromkeys(chunk_sources + resp_sources))

            source_overlap = _compute_source_overlap(
                item.get("golden_sources", []),
                actual_sources,
                metadata=response.metadata,
            )

            ragas_metrics, rationale = judge.grade(
                question=item["question"],
                answer=response.answer,
                contexts=contexts,
                reference_answer=item["reference_answer"],
            )

            row = {
                "id": qid,
                "question": item["question"],
                "demonstrates_feature": item["demonstrates_feature"],
                "intent": item.get("intent", "rag"),
                "answer": response.answer,
                "contexts": contexts,
                "golden_sources": item.get("golden_sources", []),
                "actual_sources": actual_sources,
                "source_overlap": source_overlap,
                "latency_ms": latency_ms,
                "ragas_metrics": ragas_metrics,
                "judge_rationale": rationale,
            }
            rows.append(row)
            print(
                f"      done in {latency_ms / 1000:.1f}s | "
                f"faith={ragas_metrics['faithfulness']:.2f} "
                f"prec={ragas_metrics['context_precision']:.2f} "
                f"rec={ragas_metrics['context_recall']:.2f} "
                f"rel={ragas_metrics['answer_relevancy']:.2f} "
                f"src={source_overlap:.2f}"
            )
        except Exception as exc:
            print(f"      [SKIPPED] {qid}: {exc}")
            skipped.append({"id": qid, "reason": str(exc)})

        _save_report(out_path, profile_name, profile_cfg, rows, skipped)

        if idx < len(dataset) and sleep_s > 0:
            time.sleep(sleep_s)

    agg, avg_lat, avg_overlap = _compute_aggregates(rows)
    print(
        f"-> Saved {out_path} | evaluated={agg['evaluated']} skipped={len(skipped)} | "
        f"faith={agg['faithfulness']:.3f} prec={agg['context_precision']:.3f} "
        f"rec={agg['context_recall']:.3f} rel={agg['answer_relevancy']:.3f} "
        f"src={avg_overlap:.3f} lat={avg_lat / 1000:.2f}s"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Run progressive RAG ablation evaluations.")
    parser.add_argument(
        "--profiles",
        nargs="+",
        default=list(PROFILES.keys()),
        choices=list(PROFILES.keys()),
        help="Subset of profiles to run (default: all 5).",
    )
    parser.add_argument("--limit", type=int, default=0, help="Limit number of questions (0 = all).")
    parser.add_argument("--sleep", type=float, default=4.0, help="Seconds to pause between questions.")
    parser.add_argument("--resume", action="store_true", help="Resume from existing checkpoint JSON.")
    args = parser.parse_args()

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    dataset = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    if args.limit > 0:
        dataset = dataset[: args.limit]

    judge = CrossFamilyJudge()
    for profile_name in args.profiles:
        run_profile(profile_name, dataset, judge, sleep_s=args.sleep, resume=args.resume)


if __name__ == "__main__":
    main()
