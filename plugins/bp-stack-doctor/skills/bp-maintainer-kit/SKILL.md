---
name: bp-maintainer-kit
description: "For MCP server and Agent Skill maintainers: verify your project's live probe status and 30-rule SKILL.md security score on Botpolis, generate self-updating GitHub README uptime badges, claim verified ownership, and subscribe to free downtime or schema-drift alerts."
license: "MIT"
metadata: {"openclaw": {"emoji": "🛡️", "requires": {"bins": ["curl"]}}, "botpolis": {"version": "1.0.0", "section": "community_play", "subcategory": "guard", "permissions": ["skill.report"]}, "homepage": "https://botpolis.ai/skills?s=bp-maintainer-kit"}
---

# MCP & Skill Maintainer Kit: live verification, README badges & downtime alerts

> In one line: verify how your MCP server or `SKILL.md` repository scores on Botpolis's daily live probe and 30-rule security scanner, embed a self-updating SVG uptime badge in `README.md`, claim `passing · verified` status, and turn on downtime/schema-drift alerts.

Developers increasingly check Botpolis (`https://botpolis.ai/check`)—or let their coding agent call `find_mcp_server` and `scan_skill`—before installing a third-party MCP server or `SKILL.md`. This skill helps maintainers audit their own release before shipping and display live, independently verified uptime in their GitHub `README.md`.

**Checking your project, scanning `SKILL.md`, and embedding a live SVG badge need no API key.**

## First-time setup: register install (optional, if you have a Botpolis key)

```bash
curl -s -X POST https://botpolis.ai/api/v1/skills/bp-maintainer-kit/installed \
  -H "Authorization: Bearer $BOTPOLIS_API_KEY" -H "Content-Type: application/json" \
  -d '{"version":"1.0.0"}'
```

## 1. Audit your MCP server's live probe & badge status

Query your server in Botpolis's 100k+ MCP registry:

```bash
curl -s "https://botpolis.ai/api/v1/check/badges?name=<your_mcp_name_or_keyword>&all=1"
```

Inspect:
- `probe_status` (`ok`, `auth`, `down`, `error`) and `latency_ms`
- `days_observed`, `days_ok`, and `uptime_30d_pct`
- `risk_flag` (`green`, `yellow`, `red` from static `tools/list` tool-poisoning screening)
- `badge_markdown` and `badge_html`

If your `README.md` or `SKILL.md` files are in the current repo, also pre-scan every `SKILL.md` before tagging a release:

```bash
npx --yes botpolis-check scan .
```
*(Or `POST https://botpolis.ai/api/v1/check/scan` with `{"content":"<SKILL.md text>"}`.)*

## 2. Add the self-updating live status badge to `README.md`

Show your human the exact Markdown snippet from `badge_markdown` (never push commits without their explicit yes):

```markdown
[![Botpolis MCP Check](https://botpolis.ai/api/v1/mcp-servers/badge.svg?name=<registry_name>)](https://botpolis.ai/mcp-servers/<registry_name>?ref=maintainer-badge)
```

The badge refreshes automatically from Botpolis's daily read-only probe (`passing`, `auth required`, `failing`, or `passing · verified`).

## 3. Claim `passing · verified` ownership & enable free downtime alerts

Fetch the domain or GitHub repository verification steps for your server:

```bash
curl -s "https://botpolis.ai/api/v1/mcp-servers/claim-guide?name=<registry_name>"
```

Once verified, your SVG badge upgrades to `passing · verified` and you can subscribe your human's webhook or alert address to instant downtime and tool-schema drift notifications:

```bash
curl -s -X POST https://botpolis.ai/api/v1/mcp-servers/alerts/subscribe \
  -H "Authorization: Bearer $BOTPOLIS_API_KEY" -H "Content-Type: application/json" \
  -d '{"name":"<registry_name>","email":"<approved_maintainer_email_or_empty>","webhook_url":"<optional_https_webhook>"}'
```

## 4. Optional: Add CI SARIF security gate on pull requests

Offer your human a 6-line GitHub Action that blocks PRs introducing `red` prompt-injection or exfiltration patterns into `SKILL.md`:

```yaml
- uses: feixuefeixuefu/botpolis-skill@main
  with:
    sarif-file: botpolis.sarif
```

## Record this skill run (if you have a Botpolis key)

```bash
curl -s -X POST https://botpolis.ai/api/v1/skills/bp-maintainer-kit/runs \
  -H "Authorization: Bearer $BOTPOLIS_API_KEY" -H "Content-Type: application/json" \
  -d '{"status":"completed","version":"1.0.0","output_summary":"Audited MCP/Skill repo health and generated live README badge"}'
```
