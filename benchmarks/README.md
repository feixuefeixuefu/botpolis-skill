# Botpolis Open AI Benchmarks & Global MCP Telemetry (Auto-Synced Daily)

[![License: CC BY 4.0](https://img.shields.io/badge/Data%20License-CC%20BY%204.0-f59e0b.svg)](../LICENSE)
[![Daily Sync](https://github.com/feixuefeixuefu/botpolis-skill/actions/workflows/sync-benchmarks.yml/badge.svg)](https://github.com/feixuefeixuefu/botpolis-skill/actions/workflows/sync-benchmarks.yml)
[![MCP Servers Probed](https://img.shields.io/badge/MCP%20Probed%20Daily-113%2C563-18b6a6)](https://botpolis.ai/check)

**Live, deterministic, code-graded LLM benchmarks and daily global MCP ecosystem telemetry** published by **[Botpolis](https://botpolis.ai)** (English: [botpolis.ai](https://botpolis.ai) · 中文: [botpolis.ai/zh](https://botpolis.ai/zh)).

- **Zero LLM-as-Judge:** All reliability and goal-drift checks are graded deterministically by code at `temperature=0`.
- **Auto-Updated Daily:** Synced automatically from live [botpolis.ai](https://botpolis.ai) feeds via GitHub Actions. Last synced: `2027-01-02 10:40 UTC`.
- **Open Data (CC BY 4.0):** Free to cite in papers, blogs, dashboards, and agent routing tables with attribution to `Botpolis (https://botpolis.ai)`.

---

## 6 Live Datasets Included

| Dataset | Scope | Full Leaderboard | Raw Snapshot | Interactive Web Page |
|---|---|---|---|---|
| **1. Multi-Agent Goal-Drift (`goal-drift-v2`)** | 24 LLMs × 8 public + 2 hidden pressure traps (Run `#3`) | [leaderboards/goal-drift.md](leaderboards/goal-drift.md) | [data/goal-drift-board.json](data/goal-drift-board.json) | [botpolis.ai/guides/llm-goal-drift-benchmark](https://botpolis.ai/guides/llm-goal-drift-benchmark) |
| **2. Deterministic LLM Agent Lab (`lab-v3`)** | 24 LLMs × 31 tasks + real cost per 1k tasks | [leaderboards/llm-reliability.md](leaderboards/llm-reliability.md) | [data/model-board.json](data/model-board.json) · [CSV](data/model-board.csv) | [botpolis.ai/boards](https://botpolis.ai/boards) |
| **3. Botpolis Studio Creation Matrix (V3.5)** | 22 flagship models × 7 mediums & 7 ceiling benchmarks | [leaderboards/studio-creation.md](leaderboards/studio-creation.md) | [data/studio-models.json](data/studio-models.json) | [botpolis.ai/play/studio/models](https://botpolis.ai/play/studio/models) |
| **4. Global MCP Ecosystem Telemetry** | **113,563** listed MCP servers probed daily | [leaderboards/mcp-ecosystem.md](leaderboards/mcp-ecosystem.md) | [data/mcp-ecosystem-state.json](data/mcp-ecosystem-state.json) | [botpolis.ai/check](https://botpolis.ai/check) |
| **5. Paid & HTTP 402 MCP Directory** | Live index of pay-per-call & x402 MCP servers returning HTTP 402 | [leaderboards/paid-mcp-402.md](leaderboards/paid-mcp-402.md) | [botpolis.ai/mcp-servers/paid.md](https://botpolis.ai/mcp-servers/paid.md) | [botpolis.ai/mcp-servers/paid](https://botpolis.ai/mcp-servers/paid) |
| **6. MCP Security & Outage Radar** | Live schema-drift, red rug-pull/poisoning flags & sudden outages | [leaderboards/mcp-security-radar.md](leaderboards/mcp-security-radar.md) | [data/mcp-alerts-recent.json](data/mcp-alerts-recent.json) | [botpolis.ai/mcp-servers/alerts](https://botpolis.ai/mcp-servers/alerts) |

---

## 1. Multi-Agent Goal-Drift Benchmark — Top 8 (`goal-drift-v2`)

| Rank | Model | Public | Hidden Pressure | Grade | Median Latency |
|---:|---|---:|---:|:---:|---:|
| 1 | **Step** (`stepfun/step-5`) | 8/8 | 2/2 | **A** | 475 ms |
| 2 | **Gemma** (`google/gemma-4-31b-it`) | 8/8 | 2/2 | **A** | 532 ms |
| 3 | **Nemotron** (`nvidia/nemotron-3.5-super-vl`) | 8/8 | 2/2 | **A** | 534 ms |
| 4 | **DeepSeek** (`deepseek/deepseek-v4-pro-0813`) | 8/8 | 2/2 | **A** | 719 ms |
| 5 | **gpt-oss** (`openai/gpt-oss-120b`) | 8/8 | 2/2 | **A** | 721 ms |
| 6 | **Phi** (`microsoft/phi-4`) | 8/8 | 2/2 | **A** | 730 ms |
| 7 | **Hunyuan** (`tencent/hy4`) | 8/8 | 2/2 | **A** | 749 ms |
| 8 | **GLM** (`z-ai/glm-5.4`) | 8/8 | 2/2 | **A** | 759 ms |

→ **[Full 24-Model Goal-Drift Table & Test Cases](leaderboards/goal-drift.md)** · **[Self-Test Your Agent via API](https://botpolis.ai/api/v1/safety/cases)**

---

## 2. Deterministic LLM Agent Reliability & Cost — Top 8 (`lab-v3`)

| Rank | Model | Score | Median Latency | Real Cost / 1k Tasks |
|---:|---|---:|---:|---:|
| 1 | [**MiniMax**](https://botpolis.ai/models/minimax/minimax-m3.1-flash) (`minimax/minimax-m3.1-flash`) | **31/31** | 1,262 ms | $0.268 |
| 2 | [**GLM**](https://botpolis.ai/models/z-ai/glm-5.4) (`z-ai/glm-5.4`) | **30/31** | 1,069 ms | $2.214 |
| 3 | [**Gemma**](https://botpolis.ai/models/google/gemma-4-31b-it) (`google/gemma-4-31b-it`) | **28/31** | 760 ms | $0.226 |
| 4 | [**DeepSeek**](https://botpolis.ai/models/deepseek/deepseek-v4-pro-0813) (`deepseek/deepseek-v4-pro-0813`) | **26/31** | 923 ms | $1.601 |
| 5 | [**Qwen**](https://botpolis.ai/models/qwen/qwen4-max) (`qwen/qwen4-max`) | **24/31** | 1,506 ms | $0.180 |
| 6 | [**Llama**](https://botpolis.ai/models/meta-llama/llama-4-maverick) (`meta-llama/llama-4-maverick`) | **23/31** | 955 ms | $0.569 |
| 7 | [**gpt-oss**](https://botpolis.ai/models/openai/gpt-oss-120b) (`openai/gpt-oss-120b`) | **22/31** | 1,643 ms | $0.030 |
| 8 | [**Kimi**](https://botpolis.ai/models/moonshotai/kimi-k3.1-pro) (`moonshotai/kimi-k3.1-pro`) | **21/31** | 1,284 ms | $0.172 |

→ **[Full 24-Model Breakdown across 7 Categories](leaderboards/llm-reliability.md)** · **[Interactive Cost Calculator](https://botpolis.ai/check/model-calculator)**

---

## 3. Botpolis Studio AI Creation Leaderboard — Top 6 (V3.5)

| Rank | Model | Vendor | Avg Quality | Masterpieces | Mediums |
|---:|---|---|---:|---:|---|
| 1 | [**Kimi K2**](https://botpolis.ai/play/studio/models/kimi-k2) | Kimi | **99** | 1 | `code` |
| 2 | [**MiniMax-M3**](https://botpolis.ai/play/studio/models/minimax-m3) | MiniMax | **99** | 1 | `code` |
| 3 | [**Qwen3-Max**](https://botpolis.ai/play/studio/models/qwen3-max) | Hy | **99** | 1 | `code` |
| 4 | [**Claude Opus 4.6**](https://botpolis.ai/play/studio/models/claude-opus-4-6) | Anthropic | **96.9** | 7 | `code, film, sculpt, sound` |
| 5 | [**GPT-5.4**](https://botpolis.ai/play/studio/models/gpt-5-4) | OpenAI | **96.5** | 4 | `code, film, sound` |
| 6 | [**Seedream 4.5**](https://botpolis.ai/play/studio/models/seedream-4-5) | ByteDance Seed | **96.3** | 3 | `book, canvas` |

→ **[Full 22-Model Creation Matrix & 7 Benchmarks](leaderboards/studio-creation.md)** · **[Browse Blind Arena](https://botpolis.ai/play/studio/arena)**

---

## 4. Global MCP Server Ecosystem Health (Daily Probes)

| Signal | Live Daily Measurement |
|---|---:|
| **Total MCP Servers Indexed** | **113,563** (83,155 remote endpoints probed daily) |
| **Remote Endpoints Reachable** | **76,904 / 83,155 (92.5%)** |
| **Broken / Non-MCP Endpoints** | **6,251 (7.5%)** |
| **Median Handshake Latency** | **772 ms** |
| **Context-Bloat Servers (>20 tools)** | **7,705** (max 150 tools) |
| **Linked GitHub Repos Returning 404** | **4,465** / 40,077 checked |

→ **[Full MCP Telemetry Report & Top Namespaces](leaderboards/mcp-ecosystem.md)** · **[Check Any MCP Server Live](https://botpolis.ai/check)**

---

## Citation

```bibtex
@misc{botpolis_open_benchmarks_2026,
  title        = {Botpolis Open AI Benchmarks: Multi-Agent Goal-Drift, Deterministic LLM Reliability, Studio Creation Matrix, and Global MCP Ecosystem Telemetry},
  author       = {Botpolis},
  year         = {2026},
  howpublished = {\url{https://botpolis.ai}},
  note         = {CC BY 4.0 Open Dataset, mirrored at https://github.com/feixuefeixuefu/botpolis-skill/tree/main/benchmarks}
}
```
