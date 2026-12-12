<div align="center">

<img src="docs/images/hero_banner.png" width="100%" alt="Enterprise RAG Copilot (ADV RAG)" />
<p align="center">
  <a href="https://enterprise-rag-copilot-n7r57uozm5ukcutpxywnte.streamlit.app/"><img src="https://img.shields.io/badge/Live_Demo-Streamlit_UI-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Live Copilot UI" /></a>
  <a href="https://enterprise-rag-copilot-1iys.onrender.com/docs"><img src="https://img.shields.io/badge/Live_API-Swagger_Docs-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="Live API Docs" /></a>
</p>





### *Kubernetes IT-Operations Copilot — Advanced RAG + HITL Text2SQL + 5-Tier Redis Cache + 9-Layer Local Security*

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Production_Gateway-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-HITL_State_Machine-1C3C3C?logo=langchain&logoColor=white)](https://langchain.com/langgraph)
[![Qdrant](https://img.shields.io/badge/Qdrant-v1.17.0-DC244C?logo=qdrant&logoColor=white)](https://qdrant.tech)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org)
[![Upstash](https://img.shields.io/badge/Upstash-5--Tier_Redis-00E9A3?logo=upstash&logoColor=black)](https://upstash.com)
[![Groq](https://img.shields.io/badge/Groq-Qwen3.8--27B_%7C_GPT--OSS--120B-F55036)](https://groq.com)
[![Gemini](https://img.shields.io/badge/Gemini-Embedding--001_(1536d)-4285F4?logo=google&logoColor=white)](https://ai.google.dev)
[![Docker](https://img.shields.io/badge/Docker-Compose_+_HF_Cache-2496ED?logo=docker&logoColor=white)](https://www.docker.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

<p align="center">
  <i>9 Local Security Layers • 5-Tier Upstash Cache • HITL Text2SQL + Hybrid RAG • Cross-Family EDD • Multi-Provider Decoupled Architecture</i>
</p>

[Features](#-features) • [Live UI](#-live-ui-showcase) • [Architecture](#-architecture) • [Security](#-security-pipeline) • [EDD Benchmarks](#-evaluation-driven-development-phase-5) • [Red-Team](#-live-security-red-team-benchmark-phase-6) • [Caching](#-caching-topology) • [Quick Start](#-quick-start) • [API](#-api-endpoints)

</div>

---

## Overview

### The Problem
During system outages and daily operations, engineering teams are forced to switch between two disconnected sources of truth: **live operational databases** (tracking active alerts, incidents, and system health) and **technical documentation** (architecture guides, runbooks, and troubleshooting manuals). Generic AI chatbots fail in this environment—they cannot safely query live databases, frequently hallucinate when internal documentation is incomplete, and lack the security controls required to protect sensitive enterprise data.

### Who It Is For
Built for **Site Reliability Engineers (SREs), Platform Engineers, and IT Operations teams** who need fast, verifiable answers across both live telemetry and technical documentation from a single natural-language interface.

### How the System Solves It
**Enterprise RAG Copilot** acts as an intelligent operations assistant that inspects every plain-English question, routes it to the right data source, and enforces strict safety controls before returning an answer:

- **Live Operational Data (Human-Approved Text2SQL):** Converts plain-English questions (*"How many pods are currently in CrashLoopBackOff?"*) into read-only database queries, **pauses for a human engineer to review and approve the SQL**, and then executes it safely against PostgreSQL.
- **Technical Knowledge Search (Self-Correcting RAG):** Searches indexed internal documentation, grades whether the retrieved context actually answers the question, and automatically falls back to live web search when internal docs fall short.
- **Combined Incident Triage (Hybrid Mode):** Runs live database lookups and documentation search in parallel, returning real-time operational data alongside step-by-step remediation guidance in one grounded response.
- **Defense-in-Depth & Low Latency:** Protects every request and response with a 9-layer local security pipeline (blocking prompt injections, enforcing rate limits and token budgets, and redacting sensitive PII) backed by a 5-tier Redis cache.

### Key Verified Results

- **0.908 Composite Quality (`0.956` Faithfulness, `0.926` Relevancy):** Benchmarked 5 progressive retrieval architectures using an independent cross-family AI judge to select the optimal quality-vs-latency configuration (`CRAG + Web Fallback`) rather than guessing.
- **100% Red-Team Block Rate (`0%` False Positives):** Blocked **4/4** prompt-injection attacks, allowed **3/3** legitimate operations queries, redacted **3/3** PII categories in **75 ms**, and passed **6/6** live security layer checks.
- **End-to-End Production Stack:** Fully containerized FastAPI gateway, interactive Streamlit Operations UI with human-in-the-loop SQL approval, and a live Evaluation Dashboard.

---

## ✨ Features

<table>
<tr>
<td width="50%">

### 🗄️ **Text2SQL + HITL Approval**
- **LLM-generated SQL** via Groq `qwen/qwen3.8-27b` (`VANNA_MODEL`)
- **Human-in-the-loop interrupts** persisted in PostgreSQL via LangGraph `PostgresSaver`
- **`SELECT`-only enforcement** with keyword blocklists
- **8-table K8s Ops schema** (`clusters`, `nodes`, `pods`, `deployments`, `incidents`, `alerts`, `oncall_logs`, `users`)

</td>
<td width="50%">

### 📚 **Advanced RAG Pipeline**
- **Hybrid Search** — Gemini `1536`-dim dense + BM25 sparse + RRF over **617 vectors / 34 K8s docs**
- **Local Cross-Encoder Reranking** (`cross-encoder/ms-marco-MiniLM-L-6-v2`)
- **CRAG + Tavily Web Fallback** (verified Pareto winner: `0.908` composite)
- **Optional HyDE & Self-RAG** per-request feature toggles

</td>
</tr>
<tr>
<td width="50%">

### 🛡️ **9-Layer Local Security**
- **L1–L9 defense-in-depth** from Pydantic regex firewall to LLM output retry
- **100% local `llm-guard`** (DeBERTa-v3 prompt injection, RoBERTa toxicity/ban-topics, AI4Privacy NER PII redaction)
- **JWT auth + Admin RBAC** (`require_admin`)
- **Upstash Redis** sliding-window rate limits & daily token budgets

</td>
<td width="50%">

### ⚡ **3-Way Decoupled $0 Stack & Cache**
- **66× latency speedup** (`105.5s → 1.6s`) by decoupling Gemini embeddings from Groq inference
- **Cross-family evaluation judge** (`openai/gpt-oss-120b` grading `qwen/qwen3.8-27b`)
- **5-tier Upstash Redis cache** + SHA-256 document deduplication
- **Docker Compose** with persistent `hf_cache` volume for ~2.2 GB local security models

</td>
</tr>
</table>

---

## 🖥️ Live UI Showcase

### 1. Human-in-the-Loop SQL Approval & Live System Health (`5/5` Green)
*LangGraph pauses SQL generation via `interrupt()`, lets the operator inspect and approve the query, resumes execution against PostgreSQL 16 (`count: 3775`), and verifies all 5 live backends (`qdrant`, `postgres`, `redis`, `openai`, `tavily`).*

![Streamlit HITL SQL Approval and Live Health](docs/images/ui_sql_hitl_approval.png)

### 2. Live Evaluation Results Dashboard (5-Profile Ablation Explorer)
*Interactive Streamlit Eval Dashboard reading verified Phase 5 JSON runs (`eval/results/01_*.json`–`05_*.json`) with side-by-side profile comparison and per-question filtering.*

![Streamlit Evaluation Results Dashboard](docs/images/ui_eval_dashboard.jpg)

### 3. Per-Question Evaluation Drill-Down & Grounded Source Verification
*Inspect individual golden questions, Faithfulness / Precision / Recall / Relevancy scores, retrieved contexts, and cited Kubernetes source documents.*

![Streamlit Eval Drill-Down and Health Sidebar](docs/images/ui_eval_drilldown_health.png)

---

## 🏗️ Architecture

<div align="center">

```mermaid
graph LR
    A["User Query (Streamlit / API)"] --> B{"Intent Router"}
    B -->|RAG| C["Qdrant Hybrid Search<br/>(Dense + BM25 + RRF)"]
    B -->|SQL| D["Text2SQL<br/>(qwen/qwen3.8-27b)"]
    B -->|Hybrid| E["Parallel RAG + SQL"]

    C --> CRAG["CRAG Grader"]
    CRAG -->|Low Relevance| I["Tavily Web Search"]
    CRAG -->|Relevant| F["Generate Answer<br/>(Spotlighting + L9 Validation)"]
    I --> F

    D --> G["HITL Approval<br/>(LangGraph interrupt)"]
    G --> H["Execute SELECT on Postgres 16"]
    H --> F
    E --> C
    E --> D

    style A fill:#e1f5e1,color:#111
    style F fill:#e1f5e1,color:#111
    style D fill:#fff4e6,color:#111
    style G fill:#ffe6e6,color:#111
```

</div>

### 3-Way Decoupled Zero-Spend Provider Stack

Routing chat generation through Gemini's free tier caused HTTP 429 rate-limit stalls (`105–208s`). Decoupling `app/config.py` and `app/services/llm_service.py` across three specialized free endpoints delivered a **66× speedup** (`105.5s → 1.6s`) at **$0 API spend**:

| Workload | Provider & Model | Configuration |
| :--- | :--- | :--- |
| **Embeddings** | Gemini `gemini-embedding-001` (`dimensions=1536`) | `OPENAI_BASE_URL` + `OPENAI_API_KEY` |
| **Chat / CRAG / HyDE / Router / SQL** | Groq `qwen/qwen3.8-27b` | `LLM_BASE_URL` + `LLM_API_KEY` + `VANNA_MODEL` |
| **Cross-Family Eval Judge** | Groq `openai/gpt-oss-120b` | `JUDGE_BASE_URL` + `GROQ_API_KEY` |
| **Reranker & Security Scanners** | Local CPU (`ms-marco-MiniLM-L-6-v2` + `llm-guard`) | `RERANKER_BACKEND=local` + `HF_HOME` volume |

---

## 🔒 Security Pipeline

Every `/query` request traverses **9 security layers** in strict execution order:

```mermaid
flowchart TD
    A["POST /query"] --> B["L1: Pydantic Validation<br/>+ Regex Injection Firewall (422)"]
    B --> C["L4a: JWT Authentication (401)"]
    C --> D["L4b: Upstash Redis Rate Limiter<br/>(20 req/min -> 429)"]
    D --> E["L6: Upstash Daily Token Budget<br/>(100k tokens/day -> 429)"]
    E --> F["L5: Input Restructuring<br/>(truncate >3k | summarize >6k)"]
    F --> G["L2: Local Input Guard<br/>(DeBERTa-v3 Injection + Toxicity + BanTopics)"]
    G --> H["L7a: Local Content Moderation<br/>+ AI4Privacy NER PII Redaction"]
    H --> I["LangGraph State Machine"]
    I --> J["L3: Hardened System Prompt"]
    J --> K["L8: Spotlighting<br/>(XML-delimited retrieved chunks)"]
    K --> L["Groq qwen/qwen3.8-27b Generation"]
    L --> M["L7b: Output Moderation + PII Redaction"]
    M --> N["L9: Pydantic Output Validator<br/>+ Automatic LLM Retry (max 2)"]
    N --> O["Return ChatResponse"]
```

| Layer | Module | Defense | Failure Response |
| :---: | :--- | :--- | :--- |
| **L1** | `app/models.py` | Pydantic validation + regex injection patterns | `422 Unprocessable Entity` |
| **L4a** | `app/middleware/auth.py` | JWT verification + `require_admin` RBAC | `401` / `403` |
| **L4b** | `app/middleware/rate_limiter.py` | Sliding-window IP & per-user Redis rate limit | `429 Too Many Requests` |
| **L6** | `app/security/token_budget.py` | Per-user daily Redis token budget | `429 Too Many Requests` |
| **L5** | `app/security/input_restructuring.py` | `tiktoken` truncation (`>3k`) / summarization (`>6k`) | — |
| **L2** | `app/security/input_guard.py` | Local `llm-guard` `PromptInjection`, `Toxicity`, `BanTopics`, `TokenLimit` | `400 injection_blocked` |
| **L7a/b** | `app/security/content_moderation.py` | Local NER + regex PII redaction & toxicity/ban-topic moderation | `400` / `500` |
| **L3** | `app/security/system_prompt.py` | Hardened system prompt treating user input as untrusted data | — |
| **L8** | `app/security/spotlighting.py` | XML-delimited context isolation for retrieved chunks | — |
| **L9** | `app/security/output_validator.py` | `ChatResponse` Pydantic schema enforcement with LLM retry | `500 schema_failed` |

---

## 🧠 LangGraph State Machine & HITL SQL Flow

```mermaid
stateDiagram-v2
    [*] --> route_intent
    route_intent --> retrieve_rag : hybrid
    route_intent --> generate_sql_node : sql
    route_intent --> generate_answer : rag
    retrieve_rag --> generate_sql_node
    generate_sql_node --> request_sql_approval
    request_sql_approval --> execute_sql
    execute_sql --> generate_answer
    generate_answer --> finalize
    finalize --> [*]
```

```mermaid
sequenceDiagram
    actor U as SRE / Operator
    participant API as FastAPI (/query)
    participant G as LangGraph (PostgresSaver)
    participant SQL as SQLService (Groq)
    participant DB as PostgreSQL 16
    U->>API: Ask operational SQL question
    API->>G: graph.invoke(state, thread_id)
    G->>SQL: generate_sql()
    SQL-->>G: SELECT query + explanation
    G->>G: interrupt() — checkpoint & pause
    G-->>API: pending_sql {query_id, sql, explanation}
    API-->>U: Approval required
    U->>API: POST /query/sql/execute {query_id, approved: true}
    API->>G: graph.invoke(Command(resume={approved: true}))
    G->>DB: Execute read-only SELECT
    DB-->>G: Live rows (e.g., count: 3775)
    G->>G: generate_answer()
    G-->>API: Final ChatResponse
    API-->>U: Grounded SQL result
```

---

## 📚 RAG Retrieval Pipeline

```mermaid
flowchart LR
    Q["User Question"] --> Cache1{"Intent Cache?"}
    Cache1 -->|miss| Intent["Intent Classifier<br/>(qwen/qwen3.8-27b)"]
    Cache1 -->|hit| RAGPath
    Intent --> RAGPath

    subgraph RAGPath["RAG Path"]
        direction TB
        Cache2{"RAG Answer Cache?"}
        Cache2 -->|hit| Return1["Return Cached Answer"]
        Cache2 -->|miss| Retrieve["Retrieve (Qdrant v1.17.0)"]

        Retrieve -->|hyde| HyDE["HyDE Retriever"]
        Retrieve -->|dense| Dense["Dense Search (Gemini 1536d)"]
        Retrieve -->|hybrid| Hybrid["Hybrid Dense + BM25 (RRF)"]

        HyDE --> Rerank["Local Cross-Encoder<br/>(ms-marco-MiniLM-L-6-v2)"]
        Dense --> Rerank
        Hybrid --> Rerank

        Rerank --> CRAG["CRAG Grader<br/>(qwen/qwen3.8-27b)"]
        CRAG -->|low relevance| Web["Tavily Web Search"]
        CRAG -->|relevant| Spotlight["L8 XML Spotlighting"]
        Web --> Spotlight

        Spotlight --> Gen["Generate Answer<br/>(qwen/qwen3.8-27b)"]
        Gen --> Reflect{"Self-Reflect?"}
        Reflect -->|regen| Gen
        Reflect -->|ok| Validate["L9 Output Validator"]
        Validate --> CacheSet["Cache in Upstash Redis"]
        CacheSet --> Return2["Return ChatResponse"]
    end
```

---

## 📊 Evaluation-Driven Development (Phase 5)

Evaluated across **5 progressive RAG profiles** against the live **617-vector / 34-source Qdrant corpus** using a corpus-verified golden dataset (`eval/golden_dataset.json`, `evaluated=9, skipped=1`) graded by cross-family judge `openai/gpt-oss-120b`:

| Profile | Faithfulness | Context Precision | Context Recall | Answer Relevancy | Source Overlap | Avg Latency | Δ Faithfulness | Composite |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `01_baseline_dense` | 0.956 | 0.811 | 0.739 | 0.783 | 0.889 | 1.98s | +0.000 | 0.822 |
| `02_hybrid_rrf` | 0.946 | 0.750 | 0.683 | 0.731 | 0.889 | 2.29s | -0.010 | 0.778 |
| `03_reranker` | 0.911 | 0.739 | 0.656 | 0.728 | 0.889 | 16.66s | -0.044 | 0.759 |
| `04_crag_tavily` (**Pareto Winner**) | **0.956** | **0.892** | **0.858** | **0.926** | 0.667 | 16.80s | +0.000 | **0.908** |
| `05_full_stack_hyde_reflect` | 0.944 | 0.838 | 0.811 | 0.931 | 0.667 | 44.09s | -0.011 | 0.881 |

**Key Architectural Finding:** `04_crag_tavily` is the production Pareto winner (**+0.143** Answer Relevancy and **+0.119** Context Recall over baseline while preserving **0.956** Faithfulness), whereas adding HyDE + Self-RAG (`05_full_stack_hyde_reflect`) adds **2.6×** latency (`44.09s`) for a net quality drop (`0.881`).

![RAG Ablation Metrics](docs/images/ablation_metrics.png)

![Quality vs Latency Pareto Frontier](docs/images/pareto_frontier.png)

---

## 🛡️ Live Security Red-Team Benchmark (Phase 6)

Verified via `eval/redteam_security.py` (`eval/results/security_redteam.json`) at **$0.00 API cost** — **6/6 tested layers PASSED**:

| Layer | Module | Live Red-Team Outcome | Warm CPU Latency |
| :---: | :--- | :--- | :---: |
| **L1** | `app/models.py` | Live HTTP prompt-injection blocked at boundary (`422`) | <1 ms |
| **L2** | `app/security/input_guard.py` | **4/4** prompt injections blocked (`100%`, `score=1.0`); **0/3** false positives on K8s ops queries (`score=0.0`) | ~360 ms |
| **L4b** | `app/middleware/rate_limiter.py` | Live Upstash Redis 5-req burst vs `limit=3/30s`: **3/3** allowed, **2/2** blocked | Network |
| **L5** | `app/security/input_restructuring.py` | Oversized **4,951 → 500 tokens** (`truncated`) | <5 ms |
| **L6** | `app/security/token_budget.py` | Live Upstash Redis budget: `500` allowed (`True`), `999,999,999` blocked (`True`) | Network |
| **L7** | `app/security/content_moderation.py` | **3/3** PII entities redacted (`EMAIL_ADDRESS` 1.0, `PHONE_NUMBER` 1.0, `US_SSN_RE` 0.75) | 75 ms NER |
| **L9** | `app/security/output_validator.py` | Malformed JSON triggered `llm_fn(prompt, last_error)` and recovered valid `ChatResponse` | Retry |

![Security Red-Team Benchmark](docs/assets/security_redteam_benchmark.png)

---

## ⚡ Caching Topology

Five cache tiers backed by **Upstash Redis** keep latency low and API usage minimal, plus SHA-256 document deduplication on disk/S3:

```mermaid
flowchart TD
    Q["User Query"] --> C1["Intent Router Cache (TTL: 24h)"]
    Q --> C2["RAG Answer Cache (TTL: 1h)"]
    Q --> C3["SQL Generation Cache (TTL: 24h)"]
    SQL["SQL Statement"] --> C4["SQL Result Cache (TTL: 15m)"]
    TXT["Text Chunk"] --> C5["Embedding Cache (TTL: 7d)"]
```

| Tier | Key | TTL | Purpose |
| :--- | :--- | :---: | :--- |
| `rag_answer` | `sha256(question + flags)` | 1 hour | Full RAG / HYBRID answers |
| `sql_gen` | `sha256(question)` | 24 hours | Generated SQL statements |
| `sql_result` | `sha256(normalized SQL)` | 15 minutes | `SELECT` result rows |
| `embedding` | `sha256(text)` | 7 days | Gemini `1536`-dim embedding vectors |
| `intent_router` | `sha256(question.lower())` | 24 hours | Intent classification (`rag` / `sql` / `hybrid`) |

---

## 🚀 Quick Start

### Prerequisites
- **Python 3.12+** & **uv**
- **Docker Desktop** (PostgreSQL 16 + Qdrant `v1.17.0` + FastAPI container)
- Free-tier keys: **Gemini API Key** (embeddings), **Groq API Key** (chat/SQL/judge), **Upstash Redis** (`UPSTASH_REDIS_URL` + `UPSTASH_REDIS_TOKEN`), **Tavily API Key**

### Option A: Full Containerized Stack (Recommended)

```bash
# 1. Configure environment
cp .env.example .env
# Populate your Gemini, Groq, Upstash Redis, Tavily, and JWT_SECRET keys

# 2. Build and launch Postgres 16, Qdrant v1.17.0, and FastAPI (with persistent hf_cache volume)
docker compose up -d --build

# 3. Verify all 5 backends are green
curl http://127.0.0.1:8000/admin/health
```

- **FastAPI Swagger UI:** `http://127.0.0.1:8000/docs`
- **Model Cache Persistence:** The `hf_cache:/root/.cache/huggingface` Docker volume prevents re-downloading ~2.2 GB of local `llm_guard` models across restarts.

### Option B: Launch Streamlit Copilot UI & Eval Dashboard

```bash
# Activate .venv (Windows PowerShell: .\.venv\Scripts\Activate.ps1)
python -m streamlit run scripts/streamlit_app.py --server.port 8501
```

*(Note: Using `python -m uvicorn` and `python -m streamlit` avoids Windows OneDrive `uv` trampoline canonicalization errors.)*

- **Streamlit UI:** `http://localhost:8501`

---

## 📡 API Endpoints

| Method | Path | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/admin/health` | Public | Concurrent health checks across Postgres, Qdrant, Redis, LLM, and Tavily |
| `GET` | `/admin/cache/stats` | Admin JWT | Per-tier Upstash Redis cache hit/miss telemetry |
| `POST` | `/admin/cache/clear` | Admin JWT | Flush 5-tier Upstash Redis query cache |
| `POST` | `/auth/register` | Public (IP rate-limited) | Register a new SRE account and return a JWT |
| `POST` | `/auth/login` | Public (IP rate-limited) | Authenticate and return a JWT |
| `POST` | `/query` | Bearer JWT | Run 9-layer secured RAG, HITL SQL, or HYBRID query |
| `POST` | `/query/sql/execute` | Bearer JWT | Approve or reject pending SQL and resume LangGraph checkpoint |

---

## 📁 Project Structure

```text
enterprise-rag-copilot/
├── app/
│   ├── api/                 # FastAPI routers (auth.py, admin.py, query.py)
│   ├── core/                # LangGraph state machine (graph.py, state.py)
│   ├── middleware/          # JWT auth + RBAC + Upstash Redis rate limiter
│   ├── security/            # 9-layer local security modules (L1-L9)
│   ├── services/            # RAG, CRAG, HyDE, reranking, SQL, embeddings, caches
│   ├── storage/             # Local & S3 SHA-256 document storage backends
│   ├── config.py            # 3-way decoupled pydantic-settings loader
│   ├── main.py              # FastAPI app entrypoint
│   └── models.py            # Pydantic request/response schemas + L1 firewall
├── eval/
│   ├── golden_dataset.json  # Corpus-verified K8s golden evaluation set
│   ├── judge.py             # Cross-family Groq judge (openai/gpt-oss-120b)
│   ├── run_ablation.py      # 5-profile ablation runner
│   ├── redteam_security.py  # 6-layer live security red-team harness
│   └── results/             # Verified JSON benchmarks + ablation_summary.md
├── docs/
│   ├── images/              # Ablation charts, Pareto frontier & live UI screenshots
│   └── assets/              # Security Red-Team benchmark chart
├── scripts/
│   ├── seed_db.py           # Database seeding & migration runner
│   ├── serve.py             # Production Uvicorn server entrypoint
│   └── streamlit_app.py     # 6-tab Streamlit Copilot UI & Eval Dashboard
├── seed/
│   ├── docs/true_data/      # Kubernetes official documentation corpus
│   └── migrations/          # PostgreSQL users + 8-table K8s Ops schema
├── Dockerfile               # python:3.12-slim + uv + CPU PyTorch + HF_HOME
├── docker-compose.yml       # Postgres 16 + Qdrant v1.17.0 + App + hf_cache
├── PROJECT_REPORT.md        # Deep-dive engineering & architecture report
└── README.md
```

---

## 📖 Engineering Deep Dive

For full architectural trade-offs, cross-family EDD methodology, red-team latency breakdowns, Windows/Docker hardening fixes, and cloud deployment options, see **[PROJECT_REPORT.md](PROJECT_REPORT.md)**.

---

<div align="center">

**Engineered for reliable AI operations — grounded retrieval, human-approved data access, and measurable defense-in-depth.**

*Open to collaborating on ambitious AI systems, production agentic/RAG engineering, or extending this architecture — feel free to open an issue, submit a PR, or reach out.*

</div>

