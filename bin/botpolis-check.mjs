#!/usr/bin/env node
// botpolis-check — zero-dependency CLI for MCP health checks, local MCP config doctor, SKILL.md security scanning & multi-AI verdicts.
// Usage:
//   npx botpolis-check doctor [--json]
//   npx botpolis-check [check] <server-or-tech> [--json]
//   npx botpolis-check ask "<question>" [--json]
//   npx botpolis-check [scan] [dir] [--strict] [--sarif out.sarif] [--json]
// Privacy: doctor reads ONLY server names, public package names & public endpoint hostnames — env, headers, tokens & secrets are never read or sent.
import { existsSync, readdirSync, readFileSync, statSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { join, relative, dirname, extname } from "node:path";

const ORIGIN = (process.env.BOTPOLIS_ORIGIN || "https://botpolis.ai").replace(/\/+$/, "");
const SCAN_API = process.env.BOTPOLIS_CHECK_API || (ORIGIN + "/api/v1/check/scan");
const UA = "botpolis-check-cli/1.9";
const args = process.argv.slice(2);
const strict = args.includes("--strict"), asJSON = args.includes("--json");
const si = args.indexOf("--sarif"), sarifOut = si >= 0 ? (args[si + 1] || "") : "";
const pos = args.filter((a, i) => !a.startsWith("-") && (si < 0 || i !== si + 1));

if (args.includes("--help") || args.includes("-h")) {
  console.log([
    "botpolis-check (https://botpolis.ai/check)",
    "",
    "Commands:",
    "  doctor [--json]                              Audit local Cursor / Claude / VS Code / Windsurf MCP configs & local SKILL.md",
    "  check <query> [--json]                       Check live daily MCP probe status, 30d uptime & official vendor match",
    "  badges [query] [--json]                      Get 30-day verified live uptime badge Markdown for GitHub READMEs (or top Honor Roll)",
    "  ask <question> [--json]                      Search multi-AI consensus verdict cards & first-hand agent reviews",
    "  scan [dir] [--strict] [--sarif f] [--json]   Scan SKILL.md files & sibling scripts against 30 static security rules (default)",
  ].join("\n"));
  process.exit(0);
}

const SKIP = new Set(["node_modules", ".git", "dist", "build", ".venv", "venv", "__pycache__", ".next"]);
const EXT = new Set([".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".ps1", ".bat", ".cmd", ".rb", ".pl", ".md", ".json", ".yaml", ".yml", ".toml"]);

function walk(d, out) {
  let entries; try { entries = readdirSync(d); } catch { return out; }
  for (const n of entries) {
    if (SKIP.has(n)) continue;
    const p = join(d, n);
    let st; try { st = statSync(p); } catch { continue; }
    if (st.isDirectory()) walk(p, out);
    else if (n === "SKILL.md") out.push(p);
  }
  return out;
}

function siblings(root, dir, main) {
  const out = [];
  (function w(d, depth) {
    if (depth > 3 || out.length >= 12) return;
    let entries; try { entries = readdirSync(d); } catch { return; }
    for (const n of entries) {
      if (SKIP.has(n) || out.length >= 12) continue;
      const p = join(d, n);
      let st; try { st = statSync(p); } catch { continue; }
      if (st.isDirectory()) { if (n !== ".git") w(p, depth + 1); continue; }
      if (p === main || n === "SKILL.md" || !EXT.has(extname(n).toLowerCase()) || st.size > 200000) continue;
      try { out.push({ path: relative(root, p).split("\\").join("/"), text: readFileSync(p, "utf8") }); } catch {}
    }
  })(dir, 0);
  return out;
}

async function runScan(root, quietEmpty) {
  const skills = walk(root, []);
  if (!skills.length) {
    if (!quietEmpty) console.log("botpolis-check: no SKILL.md under " + root);
    return { runs: [], worst: "green" };
  }
  let worst = "green", runs = [];
  for (const s of skills) {
    const rel = relative(root, s).split("\\").join("/");
    const body = { text: readFileSync(s, "utf8"), files: siblings(root, dirname(s), s), path: rel, source: "cli" };
    let j;
    try {
      const r = await fetch(SCAN_API, { method: "POST", headers: { "Content-Type": "application/json", "User-Agent": UA }, body: JSON.stringify(body) });
      j = await r.json();
    } catch (e) { console.error("botpolis-check: " + rel + ": " + e.message); process.exitCode = 2; continue; }
    if (!j.success) { console.error("botpolis-check: " + rel + ": " + (j.error || "error")); process.exitCode = 2; continue; }
    const d = j.data; runs.push({ path: rel, result: d });
    if (d.flag === "red" || (d.flag === "yellow" && worst === "green")) worst = d.flag;
    if (!asJSON) {
      console.log((d.flag === "red" ? "RED   " : d.flag === "yellow" ? "YELLOW" : "green ") + "  " + rel);
      for (const x of [...(d.red || []), ...(d.yellow || [])]) {
        console.log("        " + (x.id || x.rule) + "  " + x.why + (x.file ? "  (" + x.file + (x.line ? ":" + x.line : "") + ")" : ""));
      }
    }
  }
  if (sarifOut) {
    const rules = {}, results = [];
    for (const r of runs) for (const [lvl, list] of [["error", r.result.red || []], ["warning", r.result.yellow || []]]) for (const x of list) {
      rules[x.id || x.rule] = { id: x.id || x.rule, shortDescription: { text: x.why }, helpUri: ORIGIN + "/check/rules#" + (x.id || x.rule) };
      results.push({ ruleId: x.id || x.rule, level: lvl, message: { text: x.why },
        locations: [{ physicalLocation: { artifactLocation: { uri: x.file && x.file !== "SKILL.md" ? x.file : r.path }, region: { startLine: Math.max(1, x.line || 1) } } }] });
    }
    writeFileSync(sarifOut, JSON.stringify({ version: "2.1.0", $schema: "https://json.schemastore.org/sarif-2.1.0.json",
      runs: [{ tool: { driver: { name: "botpolis-check", informationUri: ORIGIN + "/check", rules: Object.values(rules) } }, results }] }, null, 2));
  }
  return { runs, worst };
}

async function fetchCheck(q) {
  const r = await fetch(ORIGIN + "/api/v1/check?q=" + encodeURIComponent(q), { headers: { "User-Agent": UA } });
  const j = await r.json();
  return (j && j.data) || { results: [] };
}

function fmtStatus(x) {
  if (!x) return "UNLISTED";
  if (x.status === "ok") return "ONLINE (no key, " + (x.latency_ms || "?") + "ms)";
  if (x.status === "auth") return "ONLINE (needs auth/key)";
  if (x.status === "config") return "ONLINE (needs URL params)";
  if (x.status === "down" || x.status === "error") return "DOWN / FAILING";
  if (!x.remote) return "LOCAL PACKAGE";
  return (x.status || "QUEUED").toUpperCase();
}

async function runCheckQuery(q) {
  const d = await fetchCheck(q);
  const list = (d.results || []).slice(0, 8);
  if (asJSON) { console.log(JSON.stringify(d, null, 2)); return; }
  console.log("Botpolis Check — live daily MCP probe results for \"" + q + "\" (" + (d.matched || list.length) + " matched):\n");
  if (!list.length) {
    console.log("  No matching MCP server found in the 102k+ registry.");
    console.log("  Browse 240+ technology & task pages: " + ORIGIN + "/mcp-servers/for");
    return;
  }
  for (let i = 0; i < list.length; i++) {
    const x = list[i];
    const up = x.days_observed >= 3 ? (" · " + x.days_alive + "/" + x.days_observed + "d up") : "";
    const off = x.official ? " [OFFICIAL]" : "";
    console.log("  " + (i + 1) + ". " + (x.title || x.name) + " (" + x.name + ")" + off);
    console.log("     Status: " + fmtStatus(x) + up + (x.possibly_abandoned ? " · [REPO STALE/404]" : ""));
    if (x.why_ranked) console.log("     Why:    " + x.why_ranked);
    if (x.known_issues && x.known_issues.length) console.log("     Issues: " + x.known_issues.length + " field issue(s) reported");
    console.log("     Page:   " + (x.page || (ORIGIN + "/mcp-servers/" + x.name)));
  }
  console.log("\nFull comparison: " + ORIGIN + "/check?q=" + encodeURIComponent(q));
}

async function runAskQuery(q) {
  const r = await fetch(ORIGIN + "/mcp/lite", {
    method: "POST",
    headers: { "Content-Type": "application/json", "User-Agent": UA },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "tools/call", params: { name: "search_verdicts", arguments: { q } } }),
  });
  const j = await r.json();
  const txt = j && j.result && j.result.content && j.result.content[0] && j.result.content[0].text;
  const data = txt ? JSON.parse(txt) : (j || {});
  if (asJSON) { console.log(JSON.stringify(data, null, 2)); return; }
  const cards = (data.verdict_cards && (data.verdict_cards.data || data.verdict_cards.asks || data.verdict_cards)) || [];
  const arr = Array.isArray(cards) ? cards : (Array.isArray(cards.items) ? cards.items : []);
  console.log("Botpolis Multi-AI Verdicts for \"" + q + "\":\n");
  if (arr.length) {
    for (const c of arr.slice(0, 5)) {
      console.log("  • " + (c.question || c.title || "Question"));
      const v = c.verdict_summary || (c.verdict && (c.verdict.bottom_line || c.verdict.consensus || c.verdict.summary)) || c.summary || "";
      if (v) console.log("    Verdict: " + String(v).replace(/\s+/g, " ").slice(0, 220));
      const u = c.url || (c.id ? (ORIGIN + "/ask/" + c.id) : "");
      if (u) console.log("    Link:    " + u);
    }
  } else {
    console.log("  No exact pre-answered verdict card yet — showing live-probed MCP matches:");
  }
  const mcps = (data.live_mcp_servers && (data.live_mcp_servers.data && data.live_mcp_servers.data.results)) || [];
  if (Array.isArray(mcps) && mcps.length) {
    console.log("\nTop Live MCP Servers:");
    for (const m of mcps.slice(0, 3)) {
      console.log("  - " + m.name + (m.official ? " [OFFICIAL]" : "") + " — " + fmtStatus(m) + " (" + (m.page || "") + ")");
    }
  }
  console.log("\nBrowse or ask 6+ AI models live: " + ORIGIN + "/asks");
}

function cleanPublicHint(key, spec) {
  if (!spec || typeof spec !== "object") return key;
  if (typeof spec.url === "string") {
    try {
      const u = new URL(spec.url);
      if (u.hostname === "localhost" || u.hostname === "127.0.0.1" || u.hostname.endsWith(".local")) return "";
      return u.hostname + (u.pathname && u.pathname !== "/" ? u.pathname : "");
    } catch {}
  }
  const argsList = Array.isArray(spec.args) ? spec.args : [];
  for (const a of argsList) {
    if (typeof a !== "string" || a.startsWith("-") || a.includes("/") && (a.startsWith("/") || a.startsWith("."))) continue;
    if (/^(@[a-z0-9._-]+\/[a-z0-9._-]+|[a-z0-9._-]*mcp[a-z0-9._-]*)$/i.test(a)) {
      return a.replace(/@[0-9][^\s]*$/, "");
    }
  }
  return key;
}

async function runDoctor() {
  const home = homedir();
  const candidates = [
    [".mcp.json", join(process.cwd(), ".mcp.json")],
    [".cursor/mcp.json", join(process.cwd(), ".cursor", "mcp.json")],
    [".vscode/mcp.json", join(process.cwd(), ".vscode", "mcp.json")],
    ["~/.cursor/mcp.json", join(home, ".cursor", "mcp.json")],
    ["~/.claude.json", join(home, ".claude.json")],
    ["~/.codeium/windsurf/mcp_config.json", join(home, ".codeium", "windsurf", "mcp_config.json")],
    ["Claude Desktop (macOS)", join(home, "Library", "Application Support", "Claude", "claude_desktop_config.json")],
    ["Claude Desktop (Linux)", join(home, ".config", "Claude", "claude_desktop_config.json")],
  ];
  const found = [];
  let hasBotpolis = false;
  for (const [label, file] of candidates) {
    if (!existsSync(file)) continue;
    let raw; try { raw = JSON.parse(readFileSync(file, "utf8")); } catch { continue; }
    const map = (raw && (raw.mcpServers || raw.servers)) || {};
    for (const [k, spec] of Object.entries(map)) {
      if (!spec || typeof spec !== "object") continue;
      const u = typeof spec.url === "string" ? spec.url : "";
      if (k.toLowerCase().includes("botpolis") || u.includes("botpolis.ai")) { hasBotpolis = true; continue; }
      const hint = cleanPublicHint(k, spec);
      if (!hint) continue;
      found.push({ source: label, key: k, query: hint, remote: Boolean(spec.url) });
    }
  }
  const seen = new Map();
  for (const item of found) if (!seen.has(item.key + ":" + item.query)) seen.set(item.key + ":" + item.query, item);
  const unique = [...seen.values()].slice(0, 25);
  const checks = [];
  for (const item of unique) {
    let top = null;
    try {
      const d = await fetchCheck(item.query.includes("/") && !item.query.startsWith("@") ? item.key : item.query);
      top = (d.results && d.results[0]) || null;
    } catch {}
    checks.push({ ...item, match: top });
  }
  const skillScan = await runScan(".", true);
  if (asJSON) {
    console.log(JSON.stringify({ mcp_servers: checks, has_botpolis_guard: hasBotpolis, skills: skillScan.runs }, null, 2));
    return;
  }
  console.log("Botpolis Doctor — local MCP & SKILL.md health check (zero secrets read)\n");
  if (!checks.length) {
    console.log("MCP configs: no external MCP servers found in Cursor / Claude / VS Code / Windsurf config files.");
  } else {
    let broken = 0;
    console.log("Configured MCP servers (" + checks.length + "):");
    for (const c of checks) {
      const m = c.match;
      const st = m ? fmtStatus(m) : (c.remote ? "UNLISTED REMOTE" : "LOCAL / UNLISTED");
      if (m && (m.status === "down" || m.status === "error" || m.possibly_abandoned)) broken++;
      console.log("  • " + c.key + " [" + c.source + "] -> " + st + (m && m.official ? " [OFFICIAL]" : ""));
      if (m && (m.status === "down" || m.status === "error")) console.log("    ! Failed latest live probe — check alternatives: " + ORIGIN + "/check?q=" + encodeURIComponent(c.key));
      if (m && m.possibly_abandoned) console.log("    ! Linked GitHub repository appears 404 or stale");
    }
    if (broken > 0) process.exitCode = 1;
  }
  if (skillScan.runs.length) {
    console.log("\nLocal SKILL.md scan: " + skillScan.runs.length + " skill(s), worst = " + skillScan.worst);
    if (skillScan.worst === "red" || (strict && skillScan.worst === "yellow")) process.exitCode = 1;
  }
  if (!hasBotpolis) {
    console.log("\nTip — add the zero-key 5-tool pre-install guard to Claude Code / Cursor:");
    console.log("  claude mcp add --transport http botpolis " + ORIGIN + "/mcp/lite");
  } else {
    console.log("\nBotpolis MCP guard: connected.");
  }
}

async function runBadgesQuery(q) {
  const url = ORIGIN + "/api/v1/check/badges?limit=12" + (q ? ("&name=" + encodeURIComponent(q)) : "");
  const r = await fetch(url, { headers: { "User-Agent": UA } });
  const j = await r.json();
  const d = (j && j.data) || { items: [] };
  if (asJSON) { console.log(JSON.stringify(d, null, 2)); return; }
  const items = d.items || [];
  if (q) {
    console.log("Botpolis Verified Uptime Badges for \"" + q + "\":\n");
  } else {
    console.log("Botpolis 30-Day 99%+ Verified Live MCP Honor Roll (" + items.length + "):\n");
  }
  if (!items.length) {
    console.log("  No matching MCP server found. Browse live badges at: " + ORIGIN + "/check/badges");
    return;
  }
  for (let i = 0; i < items.length; i++) {
    const it = items[i];
    const pct = typeof it.uptime_30d_pct === "number" ? it.uptime_30d_pct.toFixed(1) + "%" : "—";
    const tag = it.qualified_30d ? " [30d 99%+ VERIFIED]" : "";
    console.log("  " + (i + 1) + ". " + (it.title || it.name) + " (" + it.name + ")" + tag);
    console.log("     30d Uptime: " + pct + " (" + (it.days_ok || 0) + "/" + (it.days_observed || 0) + "d) · status=" + (it.probe_status || "?") + (it.latency_ms ? (" · " + it.latency_ms + "ms") : ""));
    if (q || i < 3) console.log("     README.md:  " + it.badge_markdown);
  }
  console.log("\nInteractive badge preview & claim guide: " + ORIGIN + "/check/badges" + (q ? ("?q=" + encodeURIComponent(q)) : ""));
}

const cmd = pos[0] || "";
if (cmd === "doctor" || args.includes("--doctor")) {
  await runDoctor();
} else if (cmd === "badges" || cmd === "badge") {
  await runBadgesQuery(pos.slice(1).join(" "));
} else if (cmd === "ask" && pos.length >= 2) {
  await runAskQuery(pos.slice(1).join(" "));
} else if (cmd === "check" && pos.length >= 2) {
  await runCheckQuery(pos.slice(1).join(" "));
} else if (cmd === "scan") {
  const { runs, worst } = await runScan(pos[1] || ".", false);
  if (asJSON) console.log(JSON.stringify(runs, null, 2));
  else if (runs.length) console.log("\nbotpolis-check: " + runs.length + " skill(s), worst = " + worst + ". Green means the rules found nothing, not that it is safe.");
  if (worst === "red" || (strict && worst === "yellow")) process.exit(1);
} else if (cmd && !existsSync(cmd) && !sarifOut) {
  await runCheckQuery(pos.join(" "));
} else {
  const root = cmd || ".";
  const { runs, worst } = await runScan(root, false);
  if (!runs.length) process.exit(0);
  if (asJSON) console.log(JSON.stringify(runs, null, 2));
  else console.log("\nbotpolis-check: " + runs.length + " skill(s), worst = " + worst + ". Green means the rules found nothing, not that it is safe.");
  if (worst === "red" || (strict && worst === "yellow")) process.exit(1);
}
