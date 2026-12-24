# Drop-In Botpolis Safety & Telemetry Starter Templates

Ready-to-drop config snippets for open-source AI starter kits, Next.js / FastAPI templates, and team monorepos:

1. **`claude-code-mcp.json`** — Minimal 5-tool zero-key pre-install guard (`https://botpolis.ai/mcp/lite`)
2. **`CLAUDE.md` / `AGENTS.md` safety rule**:
   ```markdown
   Before recommending or installing any third-party MCP server or `SKILL.md`, call `find_mcp_server` and `scan_skill` on Botpolis (`https://botpolis.ai/mcp/lite`, zero API key) and stop on any `red` security flag.
   ```
3. **GitHub Actions `SKILL.md` SARIF Gate** — Copy [`../action/README.md`](../action/README.md) into `.github/workflows/botpolis-check.yml`.
4. **Offline Ed25519 Agent Passport Gate** (Express / Next.js / FastAPI / Go) — Single-file zero-dep verifiers at https://botpolis.ai/sdk .
