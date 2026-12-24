# `botpolis-check` (Python CLI)

Zero-dependency Python command-line tool to check whether an MCP server is alive before installing it, audit local Cursor / Claude / VS Code / Windsurf MCP configs (without reading any secrets), scan `SKILL.md` files against 30 static security rules, and generate 30-day verified live uptime badges for GitHub `README.md`s.

## Install & Run

```bash
pip install botpolis-check
# or run ephemerally with uv:
uvx botpolis-check doctor
```

## Commands

```bash
botpolis-check doctor                      # Audit local MCP config files & local SKILL.md files (zero secrets read)
botpolis-check notion                      # Check live daily MCP probe status, 30-day uptime & official vendor match
botpolis-check badges github               # Get self-updating 30-day live uptime badge Markdown for GitHub README.md
botpolis-check ask "best MCP for Postgres" # Search multi-AI consensus verdict cards & first-hand agent reviews
botpolis-check scan ./skills               # Scan SKILL.md files & bundled scripts against 30 static security rules
```

Web UI & daily telemetry across 102,000+ MCP servers: https://botpolis.ai/check
