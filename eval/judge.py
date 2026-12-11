"""Independent cross-family LLM-as-a-Judge powered by Groq (free tier)."""

from __future__ import annotations

import json
import re
import time
from typing import Any

from openai import OpenAI

from app.config import settings

JUDGE_SYSTEM_PROMPT = """You are an impartial, strict Senior AI Evaluation Judge grading a RAG (Retrieval-Augmented Generation) system.
You must evaluate the candidate answer and retrieved contexts against the user question and reference answer.

Score each metric strictly on a float scale from 0.0 to 1.0:
- faithfulness: Are all factual claims in the candidate answer directly supported by the retrieved contexts? Penalize unsupported claims or hallucinations heavily. (0.0 = fabricated/contradicted, 1.0 = completely grounded in contexts).
- context_precision: What fraction of the retrieved contexts are genuinely relevant to answering the question, especially in the top positions? (0.0 = irrelevant noise, 1.0 = all retrieved chunks are highly relevant).
- context_recall: How well do the retrieved contexts contain the key facts needed to produce the reference answer? (0.0 = missing all key facts, 1.0 = covers all key facts).
- answer_relevancy: How directly, accurately, and completely does the candidate answer address the user question without evasion or off-topic filler? (0.0 = unhelpful/wrong, 1.0 = direct, accurate, complete).

Return ONLY a valid JSON object with exactly these keys:
{
  "faithfulness": <float 0.0-1.0>,
  "context_precision": <float 0.0-1.0>,
  "context_recall": <float 0.0-1.0>,
  "answer_relevancy": <float 0.0-1.0>,
  "rationale": "<1-2 concise sentences justifying the scores>"
}
"""


def _clamp(val: Any) -> float:
    try:
        return round(max(0.0, min(1.0, float(val))), 4)
    except (TypeError, ValueError):
        return 0.0


def _extract_json(text: str) -> dict[str, Any]:
    text = (text or "").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise


class CrossFamilyJudge:
    """Evaluates RAG outputs using a separate model family on Groq to reduce self-preference bias."""

    def __init__(self) -> None:
        if not settings.groq_api_key:
            raise ValueError("GROQ_API_KEY is missing in .env")
        self.model = settings.judge_model
        self.client = OpenAI(
            api_key=settings.groq_api_key,
            base_url=settings.judge_base_url,
        )

    def grade(
        self,
        question: str,
        answer: str,
        contexts: list[str],
        reference_answer: str,
        max_retries: int = 5,
    ) -> tuple[dict[str, float], str]:
        trimmed_contexts = [c[:1600] for c in contexts[:8]]
        context_block = (
            "\n\n".join(f"[Chunk {i + 1}]\n{c}" for i, c in enumerate(trimmed_contexts))
            if trimmed_contexts
            else "[NO CONTEXT RETRIEVED]"
        )

        user_prompt = (
            f"QUESTION:\n{question}\n\n"
            f"REFERENCE ANSWER (gold standard):\n{reference_answer}\n\n"
            f"RETRIEVED CONTEXTS:\n{context_block}\n\n"
            f"CANDIDATE ANSWER:\n{answer}\n\n"
            "Return ONLY the JSON evaluation object."
        )

        last_err: Exception | None = None
        for attempt in range(1, max_retries + 1):
            try:
                resp = self.client.chat.completions.create(
                    model=self.model,
                    temperature=0.0,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
                        {"role": "user", "content": user_prompt},
                    ],
                )
                raw = resp.choices[0].message.content or ""
                parsed = _extract_json(raw)
                metrics = {
                    "faithfulness": _clamp(parsed.get("faithfulness")),
                    "context_precision": _clamp(parsed.get("context_precision")),
                    "context_recall": _clamp(parsed.get("context_recall")),
                    "answer_relevancy": _clamp(parsed.get("answer_relevancy")),
                }
                rationale = str(parsed.get("rationale", "")).strip()
                return metrics, rationale
            except Exception as exc:
                last_err = exc
                wait_s = min(30.0, 2.5 * attempt)
                print(f"    [judge retry {attempt}/{max_retries}] {type(exc).__name__}: {exc} -> sleeping {wait_s:.1f}s")
                time.sleep(wait_s)

        raise RuntimeError(f"Groq judge failed after {max_retries} retries: {last_err}")
