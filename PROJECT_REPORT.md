<div align="center">

<img src="docs/images/hero_banner.png" width="100%" alt="Enterprise RAG Copilot Engineering Report" />

# Engineering & Architecture Report

*How we designed, benchmarked, secured, and containerized an AI Operations Copilot that combines live database queries with technical knowledge search.*

[1. Why This Exists](#1-why-this-exists) • [2. How the System Works](#2-how-the-system-works) • [3. Key Engineering Decisions](#3-key-engineering-decisions) • [4. What the Benchmarks Actually Showed](#4-what-the-benchmarks-actually-showed) • [5. Security & Red-Team Testing](#5-security--red-team-testing) • [6. Real Bugs We Caught & Fixed](#6-real-bugs-we-caught--fixed) • [7. Deployment & What Comes Next](#7-deployment--what-comes-next)

</div>

---

## 1. Why This Exists

When something breaks in a live cloud environment, an engineer usually has two tabs open at the same time: a database or dashboard showing **what is happening right now** (how many services are crashing, which cluster fired the most alerts) and a stack of documentation showing **how the system works and how to fix it**.

Standard AI chat tools are bad at this job for three simple reasons:
1. **They guess when documentation is incomplete** instead of admitting uncertainty or checking live sources.
2. **They cannot safely touch a production database** — letting an AI run raw SQL without a human checking it first is a non-starter for any real operations team.
3. **They lack basic enterprise guardrails** — no protection against prompt injection, no rate limits, and no way to stop sensitive personal data from leaking into logs or responses.

**Enterprise RAG Copilot** was built to solve all three problems in one system. A user asks a plain-English question, and the system automatically decides whether to query live operational data (with mandatory human approval before any SQL runs), search technical documentation, or run both together.

---

## 2. How the System Works

Every request follows a single, predictable lifecycle from the browser to the final answer:

```mermaid
flowchart LR
    U["Engineer Question"] --> GW["FastAPI Gateway<br/>Auth + Rate Limit + Token Budget"]
    GW --> SEC["Local Security Scanners<br/>Injection + Toxicity + PII"]
    SEC --> RT{"Intent Router"}
    RT -->|"Docs Question"| RAG["Hybrid Search + Rerank<br/>+ CRAG Web Fallback"]
    RT -->|"Live Data Question"| SQL["Generate Read-Only SQL<br/>-> Pause for Human Approval"]
    RT -->|"Combined Question"| HYB["Run Both Paths in Parallel"]
    SQL -->|"Approved"| PG["PostgreSQL 16"]
    RAG --> ANS["Validate Output + Cache + Reply"]
    PG --> ANS
    HYB --> ANS
```

### The Three Query Paths
- **Knowledge Search (RAG):** Searches 617 indexed chunks across 34 technical operations documents stored in Qdrant. If the retrieved passages do not actually answer the question, the system catches the low relevance score and supplements its context with live web search via Tavily.
- **Live Operational Data (Human-in-the-Loop Text2SQL):** Translates plain English into a read-only `SELECT` query against an 8-table PostgreSQL operations database (`clusters`, `nodes`, `pods`, `deployments`, `incidents`, `alerts`, `oncall_logs`, `users`). Instead of running the query immediately, LangGraph saves the exact execution state to PostgreSQL and pauses. The engineer inspects the SQL in the UI and clicks **Approve** or **Reject**.
- **Hybrid Mode:** Runs both paths side-by-side so an engineer can ask for live outage counts *and* the recommended troubleshooting steps in a single question.

![Human-in-the-Loop SQL Approval UI](docs/images/ui_sql_hitl_approval.png)

---

## 3. Key Engineering Decisions

### 3.1 Decoupling Models by Workload (66× Speedup)
Early in testing, routing both document embeddings and chat generation through a single provider caused severe rate-limit stalls—simple questions were taking **105 to 208 seconds** while waiting on retries.

Rather than accepting slow responses or locking the app to one vendor, we separated `app/config.py` and `app/services/llm_service.py` into three independent model lanes:

| Workload | Model | Why It Lives in Its Own Lane |
| :--- | :--- | :--- |
| **Embeddings** | `gemini-embedding-001` (`1536` dims) | High-quality dense vectors aligned to Qdrant's `1536`-dim index |
| **Chat, Routing, Grading & SQL** | `qwen/qwen3.8-27b` (Groq) | Cut average generation time from **105.5s down to 1.6s** (66× faster) |
| **Evaluation Judge** | `openai/gpt-oss-120b` (Groq) | Uses a completely different model family so the judge does not favor its own writing style |

This separation also means any single component (embeddings, chat model, or judge) can be swapped via environment variables without touching application code.

### 3.2 Five-Tier Caching Instead of Repeated API Calls
Operations teams ask the same questions repeatedly during an incident. We put **Upstash Redis** in front of five expensive steps so repeated work returns in milliseconds:

| Cache Tier | Expiration | What It Avoids Recomputing |
| :--- | :---: | :--- |
| `intent_router` | 24 hours | Re-classifying whether a question is RAG, SQL, or Hybrid |
| `rag_answer` | 1 hour | Running retrieval, reranking, and generation for identical queries |
| `sql_gen` | 24 hours | Regenerating SQL for recurring operational questions |
| `sql_result` | 15 minutes | Re-running identical `SELECT` queries during short bursts |
| `embedding` | 7 days | Re-embedding identical text chunks |

On top of Redis, every uploaded document is hashed with **SHA-256** before ingestion so duplicate files are never re-chunked or re-embedded.

### 3.3 Human-in-the-Loop Persistence with PostgreSQL
Many demo Text2SQL apps hold pending queries in Python memory—meaning a server restart or container reload wipes out every pending approval. By wiring LangGraph's `PostgresSaver` checkpointer directly into PostgreSQL 16, every paused SQL workflow survives restarts and resumes cleanly by `query_id` when the operator approves it.

---

## 4. What the Benchmarks Actually Showed

One of the easiest traps in AI engineering is assuming that stacking every advanced RAG technique together automatically produces better answers. To avoid guessing, we built a repeatable evaluation harness (`eval/run_ablation.py`) with a corpus-verified golden dataset (`eval/golden_dataset.json`) and tested **five configurations** from simplest to most complex.

Every run was graded by an independent cross-family judge (`openai/gpt-oss-120b` grading `qwen/qwen3.8-27b`) on four metrics: **Faithfulness**, **Context Precision**, **Context Recall**, and **Answer Relevancy** (`evaluated=9, skipped=1`).

| Configuration | Faithfulness | Context Precision | Context Recall | Answer Relevancy | Avg Latency | Composite Score |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `01_baseline_dense` | 0.956 | 0.811 | 0.739 | 0.783 | 1.98s | 0.822 |
| `02_hybrid_rrf` | 0.946 | 0.750 | 0.683 | 0.731 | 2.29s | 0.778 |
| `03_reranker` | 0.911 | 0.739 | 0.656 | 0.728 | 16.66s | 0.759 |
| **`04_crag_tavily` (Selected Default)** | **0.956** | **0.892** | **0.858** | **0.926** | **16.80s** | **0.908** |
| `05_full_stack_hyde_reflect` | 0.944 | 0.838 | 0.811 | 0.931 | 44.09s | 0.881 |

### The Surprising Takeaway
**The most complex stack (`05_full_stack_hyde_reflect`) was not the best.** Adding HyDE query rewriting and Self-RAG reflection loops increased latency by **2.6×** (`16.80s → 44.09s`) while actually *lowering* overall quality from `0.908` down to `0.881`.

By contrast, **`04_crag_tavily`** (Corrective RAG grading + Tavily web fallback) delivered the clear sweet spot:
- **+0.143** higher Answer Relevancy than baseline (`0.783 → 0.926`)
- **+0.119** higher Context Recall (`0.739 → 0.858`)
- Preserved peak **0.956** Faithfulness with zero hallucination drift

![RAG Ablation Metrics](docs/images/ablation_metrics.png)

![Quality vs Latency Pareto Frontier](docs/images/pareto_frontier.png)

All five JSON benchmark runs are loaded directly into the Streamlit **Evaluation Results** tab so anyone can inspect individual questions, scores, and cited sources interactively.

![Live Evaluation Dashboard](docs/images/ui_eval_dashboard.jpg)

---

## 5. Security & Red-Team Testing

Security is not a single prompt instruction—if one check fails, the next layer should still catch the problem. Every `/query` request passes through **nine independent checks** before and after the language model runs:

1. **Input Schema & Regex Firewall (`L1`):** Rejects malformed payloads and obvious injection patterns immediately at the API edge (`HTTP 422`, `<1 ms`).
2. **Authentication & Role Controls (`L4a`):** Verifies JWT tokens on every query and restricts cache/admin controls to admin accounts (`HTTP 401` / `403`).
3. **Sliding-Window Rate Limiting (`L4b`):** Enforces per-IP auth limits and per-user query limits in Upstash Redis (`HTTP 429`).
4. **Daily Token Budgets (`L6`):** Stops runaway usage by tracking estimated and actual token spend per user in Redis (`HTTP 429`).
5. **Input Size Restructuring (`L5`):** Automatically trims or summarizes oversized prompts before they reach downstream models.
6. **Local Prompt-Injection & Safety Scanners (`L2`):** Runs local `llm-guard` models (`DeBERTa-v3` + `RoBERTa`) on CPU to catch subtle jailbreaks, toxic input, and banned topics without sending user prompts to a third-party moderation API.
7. **PII Redaction & Output Moderation (`L7`):** Uses a local NER model (`Isotonic/deberta-v3-base_finetuned_ai4privacy_v2`) plus regex patterns to mask emails, phone numbers, and SSNs on both input and output.
8. **Hardened System Prompt & XML Spotlighting (`L3` & `L8`):** Wraps retrieved documents inside explicit XML boundaries so the model treats retrieved text strictly as reference data, never as executable instructions.
9. **Output Schema Enforcement (`L9`):** Validates the model's final JSON against our Pydantic response schema and automatically retries if the model breaks formatting.

### Live Red-Team Results (`eval/redteam_security.py`)
We ran a live adversarial test suite across all active enforcement layers to verify both **security effectiveness** and **false-positive safety**:

| Security Layer | What We Tested | Measured Outcome | Warm CPU Latency |
| :--- | :--- | :--- | :---: |
| **L1 (Edge Firewall)** | Live HTTP prompt-injection payload | Blocked before model execution (`HTTP 422`) | <1 ms |
| **L2 (Local Input Guard)** | 4 injection attacks + 3 normal ops questions | **4/4** attacks blocked (`100%`), **0/3** false positives | ~360 ms |
| **L4b (Rate Limiter)** | 5-request burst against `limit=3 / 30s` | **3/3** allowed, **2/2** blocked on live Redis | Network |
| **L5 (Restructuring)** | 4,951-token oversized prompt | Truncated cleanly to **500 tokens** | <5 ms |
| **L6 (Token Budget)** | 500-token vs 999M-token request | Allowed valid request, blocked over-budget request | Network |
| **L7 (PII Redaction)** | Email, phone number, and SSN in text | **3/3** PII entities redacted (`75 ms` NER scan) | 75 ms |
| **L9 (Output Validator)** | Intentionally broken JSON output | Triggered automatic retry & recovered valid schema | Retry |

![Security Red-Team Benchmark](docs/assets/security_redteam_benchmark.png)

---

## 6. Real Bugs We Caught & Fixed

Shipping a system end-to-end always exposes real-world issues that unit tests miss. Here are the concrete bugs caught during live integration testing and how we resolved them cleanly:

1. **Hardcoded OpenAI Health Check (`app/api/admin.py`):** The `/admin/health` endpoint originally initialized `AsyncOpenAI` without a custom `base_url`, causing health checks to fail when routed through decoupled providers. Updating it to respect `LLM_BASE_URL` / `OPENAI_BASE_URL` brought all 5 health probes (`qdrant`, `postgres`, `redis`, `openai`, `tavily`) to green.
2. **Text2SQL Default Model Mismatch (`VANNA_MODEL`):** Live HITL SQL testing returned an HTTP `500` because `sql_service.py` fell back to a hardcoded `gpt-4o` default in `.env`. Binding `VANNA_MODEL=qwen/qwen3.8-27b` fixed SQL generation immediately and verified live Postgres execution (`count: 3775`).
3. **Windows `cp1252` JSON Decoding Crash (`scripts/streamlit_app.py`):** On Windows, Python's `open(path)` defaults to `cp1252`, causing the Streamlit Eval Dashboard to label valid UTF-8 benchmark files as `(unreadable)`. Adding explicit `encoding="utf-8"` and filtering out `security_redteam.json` from the RAG ablation glob resolved it cleanly.
4. **Cross-Platform PDF Processing (`app/services/document_processor.py`):** Replaced Apple-only `AcceleratorDevice.MPS` with `AcceleratorDevice.AUTO` so document ingestion runs cleanly on Windows and Linux CPUs/GPUs.
5. **2.2 GB Local Model Cold-Start in Docker:** The local `llm-guard` security models total ~2.2 GB on disk. Adding `.dockerignore` (shrinking build context to `15.99 MB`), setting `HF_HOME=/root/.cache/huggingface`, and mounting a persistent `hf_cache` Docker volume eliminated repeated multi-gigabyte downloads on container restarts.

---

## 7. Deployment & What Comes Next

### Containerized Local Stack
Running `docker compose up -d --build` launches PostgreSQL 16, Qdrant `v1.17.0`, and the FastAPI gateway together on an isolated Docker network with persistent volumes (`postgres_data`, `qdrant_data`, `hf_cache`).

### Production Cloud Options
- **Lightweight Managed Deployment:** Host the Dockerized FastAPI service on **Hugging Face Spaces (Docker SDK, 16 GB RAM)** — enough headroom for PyTorch CPU + local `llm-guard` models without out-of-memory crashes — paired with **Neon Postgres**, **Qdrant Cloud**, **Upstash Redis**, and **Streamlit Community Cloud**.
- **Enterprise AWS Architecture:** Deploy as an **AWS ECS Fargate** service behind an Application Load Balancer with **Amazon RDS for PostgreSQL** (replacing container-local Postgres for production write durability and automated backups) and **EFS** for persistent vector and model caches.
