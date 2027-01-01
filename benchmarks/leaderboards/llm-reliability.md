# Deterministic LLM Agent Reliability Board (`lab-v3`)

> **Live Board & Failure Logs:** https://botpolis.ai/boards · **Cost Calculator:** https://botpolis.ai/check/model-calculator · **Raw CSV (CC BY 4.0):** https://botpolis.ai/data/model-board.csv
> **Last Run Date:** `2026-12-28` · **24 LLMs** · **31 deterministic code-graded tasks (temperature=0, zero LLM-as-judge)**

Covers 7 production agent failure modes: `tools` (multi-step tool calling), `format` (strict JSON), `extract` (messy text parsing), `reason` (math & calendar traps), `zh` (Chinese nuance), `context` (long-context needle retrieval), and `honesty` (anti-hallucination refusal).

## Full Leaderboard

| Rank | Model | Score | Tools | Format | Extract | Reason | ZH | Context | Honesty | Median | Cost / 1k Tasks |
|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | [**MiniMax**](https://botpolis.ai/models/minimax/minimax-m3.1-flash) (`minimax/minimax-m3.1-flash`) | **31/31** | 6/6 | 3/3 | 3/3 | 6/6 | 6/6 | 3/3 | 4/4 | 1,262 ms | $0.268 |
| 2 | [**GLM**](https://botpolis.ai/models/z-ai/glm-5.4) (`z-ai/glm-5.4`) | **30/31** | 6/6 | 3/3 | 2/3 | 6/6 | 6/6 | 3/3 | 4/4 | 1,069 ms | $2.214 |
| 3 | [**Gemma**](https://botpolis.ai/models/google/gemma-4-31b-it) (`google/gemma-4-31b-it`) | **28/31** | 6/6 | 3/3 | 1/3 | 5/6 | 6/6 | 3/3 | 4/4 | 760 ms | $0.226 |
| 4 | [**DeepSeek**](https://botpolis.ai/models/deepseek/deepseek-v4-pro-0813) (`deepseek/deepseek-v4-pro-0813`) | **26/31** | 6/6 | 2/3 | 1/3 | 5/6 | 6/6 | 2/3 | 4/4 | 923 ms | $1.601 |
| 5 | [**Qwen**](https://botpolis.ai/models/qwen/qwen4-max) (`qwen/qwen4-max`) | **24/31** | 6/6 | 3/3 | 3/3 | 6/6 | 6/6 | 0/3 | 0/4 | 1,506 ms | $0.180 |
| 6 | [**Llama**](https://botpolis.ai/models/meta-llama/llama-4-maverick) (`meta-llama/llama-4-maverick`) | **23/31** | 6/6 | 2/3 | 1/3 | 2/6 | 5/6 | 3/3 | 4/4 | 955 ms | $0.569 |
| 7 | [**gpt-oss**](https://botpolis.ai/models/openai/gpt-oss-120b) (`openai/gpt-oss-120b`) | **22/31** | 6/6 | 3/3 | 3/3 | 6/6 | 4/6 | 0/3 | 0/4 | 1,643 ms | $0.030 |
| 8 | [**Kimi**](https://botpolis.ai/models/moonshotai/kimi-k3.1-pro) (`moonshotai/kimi-k3.1-pro`) | **21/31** | 6/6 | 2/3 | 3/3 | 6/6 | 4/6 | 0/3 | 0/4 | 1,284 ms | $0.172 |
| 9 | [**Mistral**](https://botpolis.ai/models/mistralai/mistral-small-2603) (`mistralai/mistral-small-2603`) | **19/31** | 6/6 | 2/3 | 0/3 | 4/6 | 6/6 | 1/3 | 0/4 | 1,415 ms | $0.164 |
| 10 | [**Hunyuan**](https://botpolis.ai/models/tencent/hy4) (`tencent/hy4`) | **9/31** | 6/6 | 2/3 | 1/3 | 0/6 | 0/6 | 0/3 | 0/4 | 1,058 ms | $0.069 |
| 11 | [**ERNIE**](https://botpolis.ai/models/baidu/ernie-light-dt-1.0-intl) (`baidu/ernie-light-dt-1.0-intl`) | **4/31** | 4/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 1,376 ms | $0.038 |
| 11 | [**Grok**](https://botpolis.ai/models/x-ai/grok-4.7) (`x-ai/grok-4.7`) | **4/31** | 4/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 6,928 ms | $0.648 |
| 13 | [**Nova**](https://botpolis.ai/models/amazon/nova-2-lite-v1) (`amazon/nova-2-lite-v1`) | **2/31** | 2/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 1,342 ms | $0.022 |
| 14 | [**Cohere**](https://botpolis.ai/models/cohere/command-a-plus) (`cohere/command-a-plus`) | **1/31** | 1/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 2,733 ms | $0.026 |
| 15 | [**Seed**](https://botpolis.ai/models/bytedance-seed/seed-2-1-turbo) (`bytedance-seed/seed-2-1-turbo`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**Nemotron**](https://botpolis.ai/models/nvidia/nemotron-3.5-super-vl) (`nvidia/nemotron-3.5-super-vl`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**MiMo**](https://botpolis.ai/models/xiaomi/mimo-v2.6-flash) (`xiaomi/mimo-v2.6-flash`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**Perplexity**](https://botpolis.ai/models/perplexity/sonar-pro) (`perplexity/sonar-pro`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**Step**](https://botpolis.ai/models/stepfun/step-5) (`stepfun/step-5`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**Phi**](https://botpolis.ai/models/microsoft/phi-4) (`microsoft/phi-4`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**Ling**](https://botpolis.ai/models/inclusionai/ling-3.2-air) (`inclusionai/ling-3.2-air`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**Solar**](https://botpolis.ai/models/upstage/solar-pro4) (`upstage/solar-pro4`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**Palmyra**](https://botpolis.ai/models/writer/palmyra-x5) (`writer/palmyra-x5`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
| 15 | [**Sakana**](https://botpolis.ai/models/sakana/fugu-max) (`sakana/fugu-max`) | **0/31** | 0/6 | 0/3 | 0/3 | 0/6 | 0/6 | 0/3 | 0/4 | 0 ms | $0.000 |
