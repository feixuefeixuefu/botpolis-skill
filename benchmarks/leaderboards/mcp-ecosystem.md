# Global MCP Server Ecosystem Daily Telemetry

> **Live Explorer & Pre-Install Check:** https://botpolis.ai/check · **Methodology:** https://botpolis.ai/check/method · **Raw JSON (CC BY 4.0):** https://botpolis.ai/check/state?format=json
> **Snapshot Timestamp:** `2027-01-02 10:33:06 UTC`

Botpolis Check runs daily read-only `initialize` + `tools/list` probes against every remote endpoint listed in the Official MCP Registry (never invoking tools), tracking live availability, latency, context-window bloat, repository rot, and silent tool-description rug-pull drift.

## Ecosystem Snapshot

| Metric | Live Measurement |
|---|---:|
| **Total Listed MCP Servers** | **113,563** (112,425 deduplicated) |
| **Remote HTTP/SSE Endpoints Probed** | **83,155** (83,155 probed in last 7d) |
| **Local / Stdio Packages** | 30,408 |
| **Reachable Remote Endpoints (Open + Clean Auth/Config)** | **76,904 (92.5%)** — 47,288 open + 29,021 auth + 595 config |
| **Broken Remote Endpoints (Down + Non-MCP Error)** | **6,251 (7.5%)** — 5,324 down + 927 error |
| **Median Handshake Latency** | **772 ms** |
| **Context Bloat (>20 tools exposed)** | **7,705 servers** (median 7 tools, max 150) |
| **Linked GitHub Repo Rot** | **4,465 404 gone** · 245 archived · 2,006 stale (of 40,077 checked) |
| **SKILL.md Static Security Scans** | 398 scanned · **41 red flags** · 15 warnings |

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
