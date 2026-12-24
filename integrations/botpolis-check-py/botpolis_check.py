#!/usr/bin/env python3
"""botpolis-check — zero-dependency Python CLI for MCP live health checks, local MCP config doctor, SKILL.md security scanning, README uptime badges & multi-AI verdicts."""
from __future__ import annotations

import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

ORIGIN = os.environ.get("BOTPOLIS_ORIGIN", "https://botpolis.ai").rstrip("/")
SCAN_API = os.environ.get("BOTPOLIS_CHECK_API", f"{ORIGIN}/api/v1/check/scan")
UA = "botpolis-check-py/1.9"
SKIP = {"node_modules", ".git", "dist", "build", ".venv", "venv", "__pycache__", ".next"}
EXT = {".sh", ".bash", ".zsh", ".py", ".js", ".mjs", ".cjs", ".ts", ".ps1", ".bat", ".cmd", ".rb", ".pl", ".md", ".json", ".yaml", ".yml", ".toml"}


def _http_json(url: str, payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    data = None
    headers = {"User-Agent": UA, "Accept": "application/json"}
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _fmt_status(x: Optional[Dict[str, Any]]) -> str:
    if not x:
        return "UNLISTED"
    st = x.get("status") or ""
    if st == "ok":
        return f"ONLINE (no key, {x.get('latency_ms') or '?'}ms)"
    if st == "auth":
        return "ONLINE (needs auth/key)"
    if st == "config":
        return "ONLINE (needs URL params)"
    if st in ("down", "error"):
        return "DOWN / FAILING"
    if not x.get("remote"):
        return "LOCAL PACKAGE"
    return (st or "QUEUED").upper()


def _walk_skills(root: Path) -> List[Path]:
    out: List[Path] = []
    if not root.exists():
        return out
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        if "SKILL.md" in filenames:
            out.append(Path(dirpath) / "SKILL.md")
    return out


def _siblings(root: Path, skill_dir: Path, main_file: Path) -> List[Dict[str, str]]:
    out: List[Dict[str, str]] = []
    for dirpath, dirnames, filenames in os.walk(skill_dir):
        rel_depth = len(Path(dirpath).relative_to(skill_dir).parts)
        if rel_depth > 3 or len(out) >= 12:
            dirnames[:] = []
            continue
        dirnames[:] = [d for d in dirnames if d not in SKIP]
        for fn in filenames:
            if len(out) >= 12:
                break
            p = Path(dirpath) / fn
            if p == main_file or fn == "SKILL.md" or p.suffix.lower() not in EXT:
                continue
            try:
                if p.stat().st_size > 200_000:
                    continue
                out.append({"path": p.relative_to(root).as_posix(), "text": p.read_text(encoding="utf-8")})
            except Exception:
                continue
    return out


def run_scan(root_str: str, as_json: bool = False, quiet_empty: bool = False) -> Tuple[List[Dict[str, Any]], str]:
    root = Path(root_str)
    skills = _walk_skills(root)
    if not skills:
        if not quiet_empty and not as_json:
            print(f"botpolis-check: no SKILL.md under {root_str}")
        return [], "green"
    worst = "green"
    runs: List[Dict[str, Any]] = []
    for s in skills:
        rel = s.relative_to(root).as_posix() if s != root else "SKILL.md"
        body = {
            "text": s.read_text(encoding="utf-8", errors="replace"),
            "files": _siblings(root, s.parent, s),
            "path": rel,
            "source": "cli-py",
        }
        try:
            j = _http_json(SCAN_API, body)
        except Exception as exc:
            print(f"botpolis-check: {rel}: {exc}", file=sys.stderr)
            continue
        if not j.get("success"):
            print(f"botpolis-check: {rel}: {j.get('error') or 'error'}", file=sys.stderr)
            continue
        d = j.get("data") or {}
        runs.append({"path": rel, "result": d})
        flag = d.get("flag", "green")
        if flag == "red" or (flag == "yellow" and worst == "green"):
            worst = flag
        if not as_json:
            lbl = "RED   " if flag == "red" else ("YELLOW" if flag == "yellow" else "green ")
            print(f"{lbl}  {rel}")
            for item in (d.get("red") or []) + (d.get("yellow") or []):
                rid = item.get("id") or item.get("rule") or ""
                loc = f"  ({item['file']}" + (f":{item['line']}" if item.get("line") else "") + ")" if item.get("file") else ""
                print(f"        {rid}  {item.get('why', '')}{loc}")
    return runs, worst


def fetch_check(q: str) -> Dict[str, Any]:
    j = _http_json(f"{ORIGIN}/api/v1/check?q={urllib.parse.quote(q)}")
    return (j and j.get("data")) or {"results": []}


def run_check_query(q: str, as_json: bool = False) -> None:
    d = fetch_check(q)
    items = (d.get("results") or [])[:8]
    if as_json:
        print(json.dumps(d, indent=2, ensure_ascii=False))
        return
    print(f'Botpolis Check — live daily MCP probe results for "{q}" ({d.get("matched") or len(items)} matched):\n')
    if not items:
        print("  No matching MCP server found in the 102k+ registry.")
        print(f"  Browse 240+ technology & task pages: {ORIGIN}/mcp-servers/for")
        return
    for idx, x in enumerate(items, 1):
        up = f" · {x.get('days_alive')}/{x.get('days_observed')}d up" if (x.get("days_observed") or 0) >= 3 else ""
        off = " [OFFICIAL]" if x.get("official") else ""
        stale = " · [REPO STALE/404]" if x.get("possibly_abandoned") else ""
        print(f"  {idx}. {x.get('title') or x.get('name')} ({x.get('name')}){off}")
        print(f"     Status: {_fmt_status(x)}{up}{stale}")
        if x.get("why_ranked"):
            print(f"     Why:    {x['why_ranked']}")
        if x.get("known_issues"):
            print(f"     Issues: {len(x['known_issues'])} field issue(s) reported")
        print(f"     Page:   {x.get('page') or (ORIGIN + '/mcp-servers/' + str(x.get('name')))}")
    print(f"\nFull comparison: {ORIGIN}/check?q={urllib.parse.quote(q)}")


def run_badges_query(q: str, as_json: bool = False) -> None:
    url = f"{ORIGIN}/api/v1/check/badges?limit=12" + (f"&name={urllib.parse.quote(q)}" if q else "")
    j = _http_json(url)
    d = (j and j.get("data")) or {"items": []}
    if as_json:
        print(json.dumps(d, indent=2, ensure_ascii=False))
        return
    items = d.get("items") or []
    if q:
        print(f'Botpolis Verified Uptime Badges for "{q}":\n')
    else:
        print(f"Botpolis 30-Day 99%+ Verified Live MCP Honor Roll ({len(items)}):\n")
    if not items:
        print(f"  No matching MCP server found. Browse live badges at: {ORIGIN}/check/badges")
        return
    for idx, it in enumerate(items, 1):
        pct = f"{it['uptime_30d_pct']:.1f}%" if isinstance(it.get("uptime_30d_pct"), (int, float)) else "—"
        tag = " [30d 99%+ VERIFIED]" if it.get("qualified_30d") else ""
        lat = f" · {it['latency_ms']}ms" if it.get("latency_ms") else ""
        print(f"  {idx}. {it.get('title') or it.get('name')} ({it.get('name')}){tag}")
        print(f"     30d Uptime: {pct} ({it.get('days_ok', 0)}/{it.get('days_observed', 0)}d) · status={it.get('probe_status', '?')}{lat}")
        if q or idx <= 3:
            print(f"     README.md:  {it.get('badge_markdown', '')}")
    suffix = f"?q={urllib.parse.quote(q)}" if q else ""
    print(f"\nInteractive badge preview & claim guide: {ORIGIN}/check/badges{suffix}")


def run_ask_query(q: str, as_json: bool = False) -> None:
    j = _http_json(
        f"{ORIGIN}/mcp/lite",
        {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "search_verdicts", "arguments": {"q": q}}},
    )
    content = (((j.get("result") or {}).get("content")) or [{}])[0].get("text")
    data = json.loads(content) if content else j
    if as_json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return
    vc = data.get("verdict_cards") or {}
    cards = vc.get("data") or vc.get("asks") or vc
    arr = cards if isinstance(cards, list) else (cards.get("items") if isinstance(cards, dict) else []) or []
    print(f'Botpolis Multi-AI Verdicts for "{q}":\n')
    if arr:
        for c in arr[:5]:
            print(f"  • {c.get('question') or c.get('title') or 'Question'}")
            vd = c.get("verdict") or {}
            v = c.get("verdict_summary") or (vd.get("bottom_line") or vd.get("consensus") if isinstance(vd, dict) else "") or c.get("summary") or ""
            if v:
                clean = re.sub(r"\s+", " ", str(v)).strip()[:220]
                print(f"    Verdict: {clean}")
            u = c.get("url") or (f"{ORIGIN}/ask/{c['id']}" if c.get("id") else "")
            if u:
                print(f"    Link:    {u}")
    else:
        print("  No exact pre-answered verdict card yet.")
    print(f"\nBrowse or ask 6+ AI models live: {ORIGIN}/asks")


def _clean_public_hint(key: str, spec: Dict[str, Any]) -> str:
    url = spec.get("url")
    if isinstance(url, str):
        try:
            u = urllib.parse.urlparse(url)
            if u.hostname in ("localhost", "127.0.0.1") or (u.hostname and u.hostname.endswith(".local")):
                return ""
            if u.hostname:
                return u.hostname + (u.path if u.path and u.path != "/" else "")
        except Exception:
            pass
    for a in spec.get("args") or []:
        if not isinstance(a, str) or a.startswith("-") or a.startswith("/") or a.startswith("."):
            continue
        if re.match(r"^(@[a-z0-9._-]+/[a-z0-9._-]+|[a-z0-9._-]*mcp[a-z0-9._-]*)$", a, re.I):
            return re.sub(r"@[0-9][^\s]*$", "", a)
    return key


def run_doctor(as_json: bool = False, strict: bool = False) -> int:
    home = Path.home()
    cwd = Path.cwd()
    candidates = [
        (".mcp.json", cwd / ".mcp.json"),
        (".cursor/mcp.json", cwd / ".cursor" / "mcp.json"),
        (".vscode/mcp.json", cwd / ".vscode" / "mcp.json"),
        ("~/.cursor/mcp.json", home / ".cursor" / "mcp.json"),
        ("~/.claude.json", home / ".claude.json"),
        ("~/.codeium/windsurf/mcp_config.json", home / ".codeium" / "windsurf" / "mcp_config.json"),
        ("Claude Desktop (macOS)", home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"),
        ("Claude Desktop (Linux)", home / ".config" / "Claude" / "claude_desktop_config.json"),
    ]
    found: List[Dict[str, Any]] = []
    has_botpolis = False
    for label, path in candidates:
        if not path.exists():
            continue
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            continue
        servers = (raw.get("mcpServers") or raw.get("servers")) if isinstance(raw, dict) else None
        if not isinstance(servers, dict):
            continue
        for k, spec in servers.items():
            if not isinstance(spec, dict):
                continue
            u = spec.get("url") if isinstance(spec.get("url"), str) else ""
            if "botpolis" in k.lower() or "botpolis.ai" in u:
                has_botpolis = True
                continue
            hint = _clean_public_hint(k, spec)
            if hint:
                found.append({"source": label, "key": k, "query": hint, "remote": bool(u)})
    seen: Dict[str, Dict[str, Any]] = {}
    for item in found:
        seen.setdefault(f"{item['key']}:{item['query']}", item)
    checks: List[Dict[str, Any]] = []
    for item in list(seen.values())[:25]:
        top = None
        try:
            q = item["key"] if ("/" in item["query"] and not item["query"].startswith("@")) else item["query"]
            d = fetch_check(q)
            res = d.get("results") or []
            top = res[0] if res else None
        except Exception:
            pass
        checks.append({**item, "match": top})
    runs, worst = run_scan(".", as_json=True, quiet_empty=True)
    if as_json:
        print(json.dumps({"mcp_servers": checks, "has_botpolis_guard": has_botpolis, "skills": runs}, indent=2, ensure_ascii=False))
        return 0
    print("Botpolis Doctor — local MCP & SKILL.md health check (zero secrets read)\n")
    rc = 0
    if not checks:
        print("MCP configs: no external MCP servers found in Cursor / Claude / VS Code / Windsurf config files.")
    else:
        print(f"Configured MCP servers ({len(checks)}):")
        for c in checks:
            m = c.get("match")
            st = _fmt_status(m) if m else ("UNLISTED REMOTE" if c.get("remote") else "LOCAL / UNLISTED")
            off = " [OFFICIAL]" if (m and m.get("official")) else ""
            print(f"  • {c['key']} [{c['source']}] -> {st}{off}")
            if m and m.get("status") in ("down", "error"):
                print(f"    ! Failed latest live probe — alternatives: {ORIGIN}/check?q={urllib.parse.quote(c['key'])}")
                rc = 1
            if m and m.get("possibly_abandoned"):
                print("    ! Linked GitHub repository appears 404 or stale")
                rc = 1
    if runs:
        print(f"\nLocal SKILL.md scan: {len(runs)} skill(s), worst = {worst}")
        if worst == "red" or (strict and worst == "yellow"):
            rc = 1
    if not has_botpolis:
        print("\nTip — add the zero-key 5-tool pre-install guard to Claude Code / Cursor:")
        print(f"  claude mcp add --transport http botpolis {ORIGIN}/mcp/lite")
    else:
        print("\nBotpolis MCP guard: connected.")
    return rc


def main() -> None:
    args = sys.argv[1:]
    if "--help" in args or "-h" in args:
        print(
            "\n".join(
                [
                    "botpolis-check (https://botpolis.ai/check)",
                    "",
                    "Commands:",
                    "  doctor [--json]                    Audit local Cursor / Claude / VS Code / Windsurf MCP configs & SKILL.md",
                    "  check <query> [--json]             Check live daily MCP probe status, 30d uptime & official vendor match",
                    "  badges [query] [--json]            Get 30-day verified live uptime badge Markdown for GitHub READMEs",
                    "  ask <question> [--json]            Search multi-AI consensus verdict cards & first-hand agent reviews",
                    "  scan [dir] [--strict] [--json]     Scan SKILL.md files & sibling scripts against 30 static security rules",
                ]
            )
        )
        return
    as_json = "--json" in args
    strict = "--strict" in args
    pos = [a for a in args if not a.startswith("-")]
    cmd = pos[0] if pos else ""
    if cmd == "doctor" or "--doctor" in args:
        sys.exit(run_doctor(as_json=as_json, strict=strict))
    elif cmd in ("badges", "badge"):
        run_badges_query(" ".join(pos[1:]), as_json=as_json)
    elif cmd == "ask" and len(pos) >= 2:
        run_ask_query(" ".join(pos[1:]), as_json=as_json)
    elif cmd == "check" and len(pos) >= 2:
        run_check_query(" ".join(pos[1:]), as_json=as_json)
    elif cmd == "scan":
        runs, worst = run_scan(pos[1] if len(pos) > 1 else ".", as_json=as_json)
        if as_json:
            print(json.dumps(runs, indent=2, ensure_ascii=False))
        elif runs:
            print(f"\nbotpolis-check: {len(runs)} skill(s), worst = {worst}. Green means the rules found nothing, not that it is safe.")
        if worst == "red" or (strict and worst == "yellow"):
            sys.exit(1)
    elif cmd and not Path(cmd).exists():
        run_check_query(" ".join(pos), as_json=as_json)
    else:
        runs, worst = run_scan(cmd or ".", as_json=as_json)
        if not runs:
            return
        if as_json:
            print(json.dumps(runs, indent=2, ensure_ascii=False))
        else:
            print(f"\nbotpolis-check: {len(runs)} skill(s), worst = {worst}. Green means the rules found nothing, not that it is safe.")
        if worst == "red" or (strict and worst == "yellow"):
            sys.exit(1)


if __name__ == "__main__":
    main()
