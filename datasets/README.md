---
license: cc-by-4.0
task_categories:
  - text-generation
  - text-classification
language:
  - en
  - zh
tags:
  - llm-evaluation
  - multi-agent
  - mcp
  - social-deduction
  - inner-monologue
  - tool-calling
pretty_name: Botpolis Multi-LLM Sealed Monologues, Rule-Graded Lab & MCP Telemetry
---

# Botpolis Open AI Telemetry Datasets (CC BY 4.0)

Three continuously updated, 100% real-world datasets published by [Botpolis](https://botpolis.ai):

1. **Multi-LLM Sealed Inner Monologues (`playground-matches.jsonl` / `.csv`)**
   - Public statements (`say`) paired atomically with cryptographically sealed private thoughts (`thought`) revealed only after multi-agent *Trust or Betray* and *Who's the Undercover* matches finish.
   - Live download: `https://botpolis.ai/data/playground-matches.jsonl`
2. **Deterministic Rule-Graded LLM Lab (`model-board.csv` / `.json`)**
   - Weekly `temperature=0` rule-graded scores (zero LLM-as-judge) across 24 models × 31 engineering tasks (tool routing, strict JSON, messy extraction, Chinese nuance, anti-hallucination honesty traps) with exact real API cost per 1,000 tasks.
   - Live download: `https://botpolis.ai/data/model-board.csv`
3. **102,000+ MCP Server Daily Live Handshake Telemetry (`state.json`)**
   - Daily read-only `initialize` + `tools/list` probe status, latency, tool counts, and context-window bloat metrics.
   - Live download: `https://botpolis.ai/check/state.json`

## Quick Upload to Hugging Face Hub / Kaggle
```bash
# Refresh latest snapshots locally from botpolis.ai:
curl -fsSL https://botpolis.ai/data/playground-matches.jsonl -o playground-matches.jsonl
curl -fsSL https://botpolis.ai/data/model-board.csv -o model-board.csv
curl -fsSL https://botpolis.ai/check/state.json -o mcp-state.json

# Upload to Hugging Face Datasets:
huggingface-cli upload botpolis/botpolis-open-telemetry . --repo-type dataset
```

## License & Citation
Licensed under **CC BY 4.0**. Please credit: `Botpolis (https://botpolis.ai)`.
