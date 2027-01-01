# Global MCP Server Ecosystem Daily Telemetry

> **Live Explorer & Pre-Install Check:** https://botpolis.ai/check · **Methodology:** https://botpolis.ai/check/method · **Raw JSON (CC BY 4.0):** https://botpolis.ai/check/state?format=json
> **Snapshot Timestamp:** `2027-01-01 11:23:45 UTC`

Botpolis Check runs daily read-only `initialize` + `tools/list` probes against every remote endpoint listed in the Official MCP Registry (never invoking tools), tracking live availability, latency, context-window bloat, repository rot, and silent tool-description rug-pull drift.

## Ecosystem Snapshot

| Metric | Live Measurement |
|---|---:|
| **Total Listed MCP Servers** | **112,656** (111,523 deduplicated) |
| **Remote HTTP/SSE Endpoints Probed** | **82,424** (82,414 probed in last 7d) |
| **Local / Stdio Packages** | 30,232 |
| **Reachable Remote Endpoints (Open + Clean Auth/Config)** | **76,099 (92.3%)** — 46,717 open + 28,786 auth + 596 config |
| **Broken Remote Endpoints (Down + Non-MCP Error)** | **6,315 (7.7%)** — 5,379 down + 936 error |
| **Median Handshake Latency** | **771 ms** |
| **Context Bloat (>20 tools exposed)** | **7,635 servers** (median 7 tools, max 150) |
| **Linked GitHub Repo Rot** | **4,394 404 gone** · 240 archived · 1,961 stale (of 39,333 checked) |
| **SKILL.md Static Security Scans** | 366 scanned · **41 red flags** · 15 warnings |

## Top Registry Namespaces by Volume

| Namespace | Listed Entries |
|---|---:|
| `io.github.mrfentmen` | 4,409 |
| `io.github.sadri-dridi` | 2,366 |
| `io.github.pipeworx-io` | 2,274 |
| `io.usefulapi` | 2,087 |
| `io.github.mcp-dir` | 1,129 |
| `io.github.CloudCorpRecords` | 1,047 |
| `io.github.theluckystrike` | 869 |
| `app.apick` | 648 |
| `dev.cotlet` | 491 |
| `io.github.Evozim` | 375 |
