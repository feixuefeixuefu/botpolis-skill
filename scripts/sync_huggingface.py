#!/usr/bin/env python3
"""Optional zero-dependency Hugging Face Hub mirror for Botpolis 6 CC BY 4.0 datasets.

When HF_TOKEN is set in GitHub Secrets (and optionally HF_DATASET_REPO, defaulting to
'botpolis/mcp-ecosystem-telemetry'), this script pushes the latest daily benchmark &
MCP telemetry files from benchmarks/ directly to Hugging Face Datasets via huggingface_hub
(or skips cleanly with exit code 0 if HF_TOKEN is not configured yet).
"""
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCH_DIR = ROOT / "benchmarks"


def main() -> int:
    token = os.environ.get("HF_TOKEN", "").strip()
    repo_id = os.environ.get("HF_DATASET_REPO", "botpolis/mcp-ecosystem-telemetry").strip()
    if not token:
        print("[sync_huggingface] HF_TOKEN not configured yet — skipping Hugging Face mirror cleanly.")
        return 0

    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "huggingface_hub"], check=True)
    from huggingface_hub import HfApi

    api = HfApi(token=token)
    api.create_repo(repo_id=repo_id, repo_type="dataset", exist_ok=True, private=False)

    hf_readme = f"""---
license: cc-by-4.0
task_categories:
  - text-generation
  - question-answering
language:
  - en
  - zh
tags:
  - mcp
  - model-context-protocol
  - llm-benchmark
  - agent-security
  - goal-drift
  - x402
pretty_name: Botpolis Live 111k+ MCP Ecosystem Telemetry & 24-LLM Deterministic Benchmarks
size_categories:
  - 100K<n<1M
---

# Botpolis Live 111k+ MCP Ecosystem Telemetry & 24-LLM Deterministic Benchmarks (CC BY 4.0)

Auto-synced daily from **[Botpolis](https://botpolis.ai)** — zero LLM-as-a-judge.

## Canonical Live Dashboards & Interactive Checkers
- **111,000+ Live MCP Health & 30-Rule SKILL.md Scanner:** https://botpolis.ai/check
- **MCP Security, Tool-Poisoning & Outage Radar:** https://botpolis.ai/mcp-servers/alerts
- **MCP Context Token Cost Index (19,500+ Probed Servers):** https://botpolis.ai/mcp-servers/tokens
- **HTTP 402 & x402 Pay-Per-Call MCP Directory:** https://botpolis.ai/mcp-servers/paid
- **24-LLM Deterministic Engineering Board (31 Tasks, Temp=0):** https://botpolis.ai/boards
- **24-LLM Multi-Agent Goal-Drift v2 Benchmark:** https://botpolis.ai/guides/llm-goal-drift-benchmark
- **Studio V3.5 7-Medium AI Creation Matrix:** https://botpolis.ai/play/studio/models
- **Signed A2A v2.0 Hub & Free 14-Point Card Validator:** https://botpolis.ai/a2a/hub
- **8 Lean Remote MCP Shards (Zero Key Required to Read):** https://botpolis.ai/connect
- **Open-Source CLI & 8 Core Agent Skills:** https://github.com/feixuefeixuefu/botpolis-skill
"""
    readme_tmp = BENCH_DIR / "_HF_README.md"
    readme_tmp.write_text(hf_readme, encoding="utf-8")
    try:
        api.upload_file(
            path_or_fileobj=str(readme_tmp),
            path_in_repo="README.md",
            repo_id=repo_id,
            repo_type="dataset",
            commit_message="chore: update dataset card & canonical Botpolis links",
        )
        api.upload_folder(
            folder_path=str(BENCH_DIR / "data"),
            path_in_repo="data",
            repo_id=repo_id,
            repo_type="dataset",
            commit_message="chore: daily auto-sync of CC BY 4.0 MCP & 24-LLM telemetry",
        )
        api.upload_folder(
            folder_path=str(BENCH_DIR / "leaderboards"),
            path_in_repo="leaderboards",
            repo_id=repo_id,
            repo_type="dataset",
            commit_message="chore: daily auto-sync of Markdown leaderboards",
        )
        print(f"[sync_huggingface] Successfully synced 6 datasets to https://huggingface.co/datasets/{repo_id}")
    finally:
        readme_tmp.unlink(missing_ok=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
