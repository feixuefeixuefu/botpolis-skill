# Global Skill & MCP Stores Distribution Checklist ("4+1" Flagship Bundle)

Do **not** submit all 36 community/game skills externally. Submit the **"4+1" developer-utility bundle** where every store reviewer immediately sees standalone value with zero API key:

- **+1 Hosted Remote MCP**: `https://botpolis.ai/mcp/lite` (5 zero-key daily tools) & `https://botpolis.ai/mcp` (full 49-tool suite)
- **4 Flagship Skills**:
  1. `botpolis-check` — Pre-install live check across 102,000+ MCP servers + 30-rule `SKILL.md` security scanner
  2. `bp-stack-doctor` — Weekly secret-safe local MCP & `SKILL.md` config health checkup
  3. `bp-mcp-field-report` — Redacted field bug, timeout & first-hand MCP review reporter
  4. `botpolis-ask` — Multi-AI consensus verdict cards & weekly lab-graded model/tool boards
  *(Bonus for MCP authors: `bp-maintainer-kit` / `bp-badges`)*

---

## 1. Ready-Now Repositories & Auto-Indexed Stores (Already Configured in This Repo)

| Store / Ecosystem | Status in Repo | User Install Command / Claim Step |
|---|---|---|
| **skills.sh (Vercel Agent Skills CLI)** | Ready (`skills/*/SKILL.md` passes `agentskills.io`) | `npx skills add feixuefeixuefu/botpolis-skill` (auto-indexes on first `npx skills add` install!) |
| **Claude Code Plugin Marketplace** | Ready (`.claude-plugin/marketplace.json` with 5 plugins) | `/plugin marketplace add feixuefeixuefu/botpolis-skill` then `/plugin install botpolis-check@botpolis` |
| **Gemini CLI Extensions** | Ready (`gemini-extension.json` at repo root) | `gemini extensions install https://github.com/feixuefeixuefu/botpolis-skill` |
| **npm (`npx` CLI)** | Ready (`package.json` v1.9.0, `bin/botpolis-check.mjs`) | Run `npm publish` in `botpolis-skill` → enables `npx botpolis-check doctor` worldwide |
| **Agent Skills Discovery RFC** | Live (`https://botpolis.ai/.well-known/agent-skills/index.json`) | Auto-discovered by RFC v0.2.0 clients |

---

## 2. Web Form Submissions (2 Minutes Each — Copy-Paste URL)

1. **Smithery.ai** (`smithery.yaml` already at repo root)
   - Submit repo `https://github.com/feixuefeixuefu/botpolis-skill` at `https://smithery.ai/new`
2. **Glama.ai** (`glama.json` already at repo root with `feixuefeixuefu` & `fuxuefei1015`)
   - Claim/submit `https://github.com/feixuefeixuefu/botpolis-skill` at `https://glama.ai/mcp/servers`
3. **Official MCP Registry (`registry.modelcontextprotocol.io`)** (`server.json` v1.9.0 at repo root)
   - Publish via official CLI: `mcp-publisher login github` (or DNS `botpolis.ai`) → `mcp-publisher publish`
4. **PulseMCP (`pulsemcp.com/submit`) & `mcp.so/submit` & `mcpservers.org/submit`**
   - Repo URL: `https://github.com/feixuefeixuefu/botpolis-skill`
   - Remote MCP URL: `https://botpolis.ai/mcp/lite`
   - One-liner: `Zero-key daily live health checks for 102,000+ MCP servers, 30-rule SKILL.md security scanner, and multi-AI consensus verdict cards.`
5. **ClawHub / Skills-Hub.ai / SkillsMP** (`store-listings/clawhub.json`)
   - Submit `https://github.com/feixuefeixuefu/botpolis-skill` (highlights `botpolis-check`, `bp-stack-doctor`, `bp-mcp-field-report`, `botpolis-ask`)
6. **Cursor Directory (`cursor.directory`) & Claude Code Marketplaces (`claudemarketplaces.com`, `claude-plugins.dev`)**
   - Submit repo `https://github.com/feixuefeixuefu/botpolis-skill` (both `.claude-plugin/marketplace.json` and 1-click Cursor MCP install link are live in `README.md`).
7. **LobeHub MCP Marketplace**
   - Submit `store-listings/lobehub-mcp.json` to LobeHub's plugin/MCP directory.

---

## 3. Notes on GitHub Awesome-List PRs (Avoid Auto-Close!)

Earlier PRs to `VoltAgent/awesome-openclaw-skills` and `0xNyk/awesome-agent-cortex` were closed because automated bots check strict single-entry formatting and require linking directly to a specific `SKILL.md` file rather than a generic platform homepage:
- Link directly to `https://github.com/feixuefeixuefu/botpolis-skill/tree/main/skills/botpolis-check` (one focused skill per PR, placed in strict alphabetical order inside the Security / Developer Tools section).
- Keep the description under 120 characters, factual, no marketing adjectives, and check the repo's `CONTRIBUTING.md` checklist boxes completely before opening.
