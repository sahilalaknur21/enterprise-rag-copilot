# Enterprise RAG Copilot — Engineering & Architecture Report

## 1. Executive Summary
This project implements a production-grade **Kubernetes IT-Operations Copilot** from scratch, unifying **Advanced RAG**, **Human-in-the-Loop (HITL) Text2SQL**, **5-Tier Redis Caching**, **9-Layer LLM Security**, **Evaluation-Driven Development (EDD)**, **FastAPI**, **Streamlit**, and **Docker** on a **100% free-tier ($0/month) decoupled AI stack**.

## 2. Architecture & Design Decisions

### 2.1 LangGraph Orchestration & HITL SQL Persistence
- `app/core/graph.py` compiles a stateful LangGraph workflow backed by a **PostgreSQL 16** checkpointer (`PostgresSaver`).
- `router_service.py` classifies incoming queries into `rag`, `sql`, or `hybrid`.
- On `sql` routes, `sql_service.py` generates a `SELECT`-only PostgreSQL query and pauses execution via LangGraph `interrupt()`, returning a `pending_sql` payload (`query_id`, `sql`, `explanation`) to the caller.
- The operator inspects and approves or rejects the SQL via `POST /query/sql/execute` (or the Streamlit **SQL Approval** tab), resuming the exact persisted thread via `Command(resume={"approved": ...})`.

### 2.2 3-Way Decoupled Free-Tier Provider Architecture
During Phase 5 evaluation, routing chat generation through Gemini's free tier triggered HTTP 429 rate limits with 105-208s retry stalls. Decoupling `app/config.py` and `app/services/llm_service.py` across three specialized free endpoints delivered a **66x latency speedup** (`105.5s` -> `1.6s`) at **$0 spend**:
1. **Embeddings:** Google Gemini OpenAI-compatible endpoint (`gemini-embedding-001`, `dimensions=1536`) matching Qdrant's `VECTOR_SIZE = 1536`.
2. **Generation / CRAG / HyDE / Router / Text2SQL:** Groq free tier (`qwen/qwen3.8-27b` via `LLM_BASE_URL`, `LLM_API_KEY`, and `VANNA_MODEL`).
3. **Evaluation Judge:** Groq free tier (`openai/gpt-oss-120b` via `JUDGE_BASE_URL`), enforcing **cross-family judging** so the evaluator never shares model-family biases with the generator.

### 2.3 5-Tier Caching & Document Deduplication
- **Upstash Redis** caches `rag_answer` (1h), `sql_gen` (24h), `sql_result` (15m), `embedding` (7d), and `intent_router` (24h), exposed via admin-only `GET /admin/cache/stats` and `POST /admin/cache/clear`.
- SHA-256 content hashing prevents duplicate chunking and embedding during corpus ingestion (`seed/docs/true_data/`, 34 indexed sources / 617 vectors).

## 3. Evaluation-Driven Development (Phase 5)
Rather than assuming "more RAG techniques = better quality," five progressive profiles were benchmarked on `eval/golden_dataset.json` (`evaluated=9, skipped=1`):

| Profile | Faithfulness | Precision | Recall | Relevancy | Avg Latency | Composite |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `01_baseline_dense` | 0.956 | 0.811 | 0.739 | 0.783 | 1.98s | 0.822 |
| `02_hybrid_rrf` | 0.946 | 0.750 | 0.683 | 0.731 | 2.29s | 0.778 |
| `03_reranker` | 0.911 | 0.739 | 0.656 | 0.728 | 16.66s | 0.759 |
| `04_crag_tavily` (**Production Default**) | **0.956** | **0.892** | **0.858** | **0.926** | 16.80s | **0.908** |
| `05_full_stack_hyde_reflect` | 0.944 | 0.838 | 0.811 | 0.931 | 44.09s | 0.881 |

**Takeaway:** Corrective RAG + Tavily web fallback (`04_crag_tavily`) delivered the highest composite score (`0.908`), outperforming the full HyDE + Self-RAG stack (`0.881`) at **2.6x lower latency**.

![Ablation Metrics](docs/images/ablation_metrics.png)

![Pareto Frontier](docs/images/pareto_frontier.png)

## 4. 9-Layer Defense-in-Depth Security (Phase 6)
Every `/query` request passes through nine independent defenses:
- **L1 (`app/models.py`):** Pydantic input validation & regex prompt-injection firewall (`422`).
- **L2 (`app/security/input_guard.py`):** Local `llm_guard` classifiers (`protectai/deberta-v3-base-prompt-injection-v2`, `unitary/unbiased-toxic-roberta`, `MoritzLaurer/roberta-base-zeroshot-v2.0-c`, `TokenLimit=4096`) — **4/4 injections blocked**, **0/3 false positives**, ~360 ms warm CPU.
- **L3 (`app/security/system_prompt.py`):** Hardened system prompt.
- **L4a / L4b (`app/middleware/auth.py`, `app/middleware/rate_limiter.py`):** JWT authentication + RBAC (`require_admin`) + sliding-window IP & per-user Upstash Redis rate limiting (`429`).
- **L5 (`app/security/input_restructuring.py`):** `tiktoken`-based truncation/summarization (**4,951 -> 500 tokens** verified).
- **L6 (`app/security/token_budget.py`):** Per-user daily Redis token budget enforcement (`429`).
- **L7 (`app/security/content_moderation.py`):** Local `Isotonic/deberta-v3-base_finetuned_ai4privacy_v2` NER + regex PII redaction (**3/3 PII redacted in 75 ms**) + output toxicity/ban-topic filtering.
- **L8 (`app/security/spotlighting.py`):** XML-delimited context isolation for retrieved chunks.
- **L9 (`app/security/output_validator.py`):** Structured `ChatResponse` Pydantic validation with automatic LLM retry on malformed JSON.

![Security Red-Team Benchmark](docs/assets/security_redteam_benchmark.png)

## 5. Production Hardening & Cross-Platform Fixes Verified
1. **Cross-Platform PDF Acceleration:** Replaced Mac-only `AcceleratorDevice.MPS` with `AcceleratorDevice.AUTO` in `app/services/document_processor.py`.
2. **Decoupled Health Check:** Updated `_ping_openai()` in `app/api/admin.py` to honor `LLM_BASE_URL` and `LLM_API_KEY` instead of hardcoding OpenAI's default endpoint.
3. **Text2SQL Model Routing:** Bound `VANNA_MODEL=qwen/qwen3.8-27b` so LangGraph `generate_sql_node` routes cleanly through Groq.
4. **Windows UTF-8 & Eval Dashboard Filtering:** Patched `_load_eval_file()` in `scripts/streamlit_app.py` with `encoding="utf-8"` (fixing Windows `cp1252` decode errors) and excluded `security_redteam.json` from the RAG ablation glob.
5. **Containerized Model Caching:** Mounted a persistent `hf_cache:/root/.cache/huggingface` volume with `HF_HOME` and added `.dockerignore` (trimming build context to `15.99 MB`) so containers do not re-download ~2.2 GB of local `llm_guard` models on restart.

## 6. Cloud Deployment Architecture
- **Zero-Spend Portfolio Deployment:** Deploy the Dockerized FastAPI service on **Render** or **Hugging Face Spaces (Docker SDK)** + Streamlit UI on **Streamlit Community Cloud**, backed by free managed **Neon Postgres**, **Qdrant Cloud**, and **Upstash Redis**.
- **Enterprise AWS Deployment:** Single **AWS ECS Fargate** task (`app`, `qdrant`, `postgres` sidecars) with **EFS** for Qdrant/HF model persistence and **Amazon RDS for PostgreSQL** for production write durability.
