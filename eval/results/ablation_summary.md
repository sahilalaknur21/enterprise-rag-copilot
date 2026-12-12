# Progressive RAG Ablation Results (Cross-Family EDD)

- **Generator:** `qwen/qwen3.8-27b`
- **Independent Judge:** `openai/gpt-oss-120b` (Groq)
- **Dataset:** `eval/golden_dataset.json` (9 questions)

| Profile | Faithfulness | Context Precision | Context Recall | Answer Relevancy | Source Overlap | Avg Latency (s) | Delta Faithfulness |
|---|---:|---:|---:|---:|---:|---:|---:|
| `01_baseline_dense` | 0.956 | 0.811 | 0.739 | 0.783 | 0.889 | 1.98 | +0.000 |
| `02_hybrid_rrf` | 0.946 | 0.750 | 0.683 | 0.731 | 0.889 | 2.29 | -0.010 |
| `03_reranker` | 0.911 | 0.739 | 0.656 | 0.728 | 0.889 | 16.66 | -0.044 |
| `04_crag_tavily` | 0.956 | 0.892 | 0.858 | 0.926 | 0.667 | 16.80 | +0.000 |
| `05_full_stack_hyde_reflect` | 0.944 | 0.838 | 0.811 | 0.931 | 0.667 | 44.09 | -0.011 |
