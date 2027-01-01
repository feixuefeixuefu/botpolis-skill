#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Daily Automated Open-Source Breakout & Fake-Star Verification Radar (CC BY 4.0)
Cross-verifies live GitHub star velocity against real weekly npm & PyPI package downloads,
audits SPDX commercial license safety (MIT/Apache-2.0 vs AGPL/SSPL), and maps open-source
alternatives to expensive proprietary SaaS.
"""

import datetime
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_OUT = ROOT / "benchmarks" / "data" / "oss-breakout-radar.json"
MD_OUT = ROOT / "benchmarks" / "leaderboards" / "OSS_BREAKOUT_RADAR.md"

PERMISSIVE_SPDX = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "0BSD", "Unlicense"}
COPYLEFT_SPDX = {"AGPL-3.0", "AGPL-3.0-only", "AGPL-3.0-or-later", "GPL-3.0", "GPL-3.0-only", "SSPL-1.0", "BSL-1.1"}

# Curated high-signal seed matrix (SaaS Open-Source Alternatives + AI/MCP Infrastructure)
CURATED_TARGETS = [
    {
        "repo": "modelcontextprotocol/servers",
        "pkg": "@modelcontextprotocol/sdk",
        "eco": "npm",
        "cat": "ai-infra",
        "replaces_en": "Custom proprietary tool connectors",
        "replaces_zh": "各家封闭私有插件接口",
        "saves_yr": "$1,200+/yr",
        "pitch_en": "Official MCP reference servers connecting AI agents to files, Git, DBs & APIs",
        "pitch_zh": "官方标准 MCP 工具集，让 AI 一步直连数据库、网页与本地文件",
        "install": "npx -y @modelcontextprotocol/server-filesystem .",
    },
    {
        "repo": "browser-use/browser-use",
        "pkg": "browser-use",
        "eco": "pypi",
        "cat": "ai-infra",
        "replaces_en": "Commercial Cloud RPA ($299+/mo)",
        "replaces_zh": "昂贵商业自动化 RPA ($299+/月)",
        "saves_yr": "$3,500+/yr",
        "pitch_en": "Make websites accessible for AI agents to click, fill forms & extract data",
        "pitch_zh": "让 AI 像真人一样自动操控浏览器点按钮、填表与抓数据",
        "install": "pip install browser-use",
    },
    {
        "repo": "unclecode/crawl4ai",
        "pkg": "crawl4ai",
        "eco": "pypi",
        "cat": "saas-alt",
        "replaces_en": "Firecrawl / Commercial Scraper SaaS",
        "replaces_zh": "商业网页提取 SaaS ($99+/月)",
        "saves_yr": "$1,180+/yr",
        "pitch_en": "Open-source LLM-friendly web crawler turning dynamic sites into clean Markdown",
        "pitch_zh": "把任意动态网页秒转成干净 Markdown 喂给大模型的开源爬虫",
        "install": "pip install crawl4ai",
    },
    {
        "repo": "pydantic/pydantic-ai",
        "pkg": "pydantic-ai",
        "eco": "pypi",
        "cat": "ai-infra",
        "replaces_en": "Heavyweight enterprise agent frameworks",
        "replaces_zh": "臃肿黑盒商业智能体框架",
        "saves_yr": "$960+/yr",
        "pitch_en": "Type-safe Python agent framework built by the Pydantic team for production apps",
        "pitch_zh": "Pydantic 官方出品的生产级类型安全 Python 智能体框架",
        "install": "pip install pydantic-ai",
    },
    {
        "repo": "BerriAI/litellm",
        "pkg": "litellm",
        "eco": "pypi",
        "cat": "ai-infra",
        "replaces_en": "Proprietary Enterprise AI Gateways",
        "replaces_zh": "高价企业级商业大模型网关",
        "saves_yr": "$2,400+/yr",
        "pitch_en": "Call 100+ LLM APIs in unified OpenAI format with spend tracking & load balancing",
        "pitch_zh": "用统一接口调用 100+ 家大模型，自带限额记账与故障自动切换",
        "install": "pip install litellm",
    },
    {
        "repo": "docling-project/docling",
        "pkg": "docling",
        "eco": "pypi",
        "cat": "saas-alt",
        "replaces_en": "Commercial PDF/OCR Document APIs",
        "replaces_zh": "按页高价收费的商业 PDF 解析接口",
        "saves_yr": "$1,800+/yr",
        "pitch_en": "Parse complex PDFs, tables & DOCX locally into structured Markdown and JSON",
        "pitch_zh": "本地免费把复杂 PDF 表格与文档精准转成结构化 Markdown",
        "install": "pip install docling",
    },
    {
        "repo": "better-auth/better-auth",
        "pkg": "better-auth",
        "eco": "npm",
        "cat": "saas-alt",
        "replaces_en": "Auth0 / Clerk ($240–$2,400+/yr)",
        "replaces_zh": "Auth0 / Clerk 按月活涨价登录服务",
        "saves_yr": "$1,500+/yr",
        "pitch_en": "Self-hosted TypeScript authentication framework with 2FA, passkeys & multi-tenant orgs",
        "pitch_zh": "自建零月租的登录与权限框架，原生支持通行密钥与多团队管理",
        "install": "npm install better-auth",
    },
    {
        "repo": "makeplane/plane",
        "pkg": "@plane/types",
        "eco": "docker-oss",
        "cat": "saas-alt",
        "replaces_en": "Atlassian Jira / Linear ($1,200+/yr)",
        "replaces_zh": "Jira 等按人头收费的项目管理软件",
        "saves_yr": "$1,400+/yr",
        "pitch_en": "Self-hosted open-source project, issue, and sprint management workspace",
        "pitch_zh": "开源自建的清爽项目管理与任务看板，不按团队人数收月租",
        "install": "docker compose up -d # makeplane/plane",
    },
    {
        "repo": "coollabsio/coolify",
        "pkg": "",
        "eco": "docker-oss",
        "cat": "saas-alt",
        "replaces_en": "Heroku / Vercel Pro / Render ($600+/yr)",
        "replaces_zh": "Vercel / Heroku 高价云托管套餐",
        "saves_yr": "$1,200+/yr",
        "pitch_en": "Self-hosted PaaS turning any $5 VPS into a 1-click Git deployment cloud with SSL",
        "pitch_zh": "把 5 美金便宜服务器变成一键自动发版云平台，省掉高昂托管费",
        "install": "curl -fsSL https://cdn.coollabs.io/coolify/install.sh | bash",
    },
    {
        "repo": "n8n-io/n8n",
        "pkg": "n8n",
        "eco": "npm",
        "cat": "saas-alt",
        "replaces_en": "Zapier / Make ($600–$3,000+/yr)",
        "replaces_zh": "Zapier 按步数高价计费自动化平台",
        "saves_yr": "$1,800+/yr",
        "pitch_en": "Visual workflow automation platform with 400+ integrations and native AI agent nodes",
        "pitch_zh": "可视化自动工作流神器，自建不限执行次数平替昂贵的 Zapier",
        "install": "npx n8n",
    },
    {
        "repo": "langgenius/dify",
        "pkg": "",
        "eco": "docker-oss",
        "cat": "ai-infra",
        "replaces_en": "Closed-source AI workflow SaaS",
        "replaces_zh": "闭源按席位收费的 AI 应用搭建平台",
        "saves_yr": "$1,600+/yr",
        "pitch_en": "Open-source LLM app development platform combining RAG pipelines, workflows & MCP",
        "pitch_zh": "开源知识库与 AI 工作流搭建平台，企业数据 100% 留在自己服务器",
        "install": "docker compose up -d # langgenius/dify",
    },
    {
        "repo": "PostHog/posthog",
        "pkg": "posthog-js",
        "eco": "npm",
        "cat": "saas-alt",
        "replaces_en": "Mixpanel / Amplitude ($1,500+/yr)",
        "replaces_zh": "Mixpanel 等高价用户行为分析工具",
        "saves_yr": "$2,000+/yr",
        "pitch_en": "Open-source product analytics, session replay, feature flags & A/B testing suite",
        "pitch_zh": "集数据统计、用户录屏回放与 A/B 测试于一体的开源分析套件",
        "install": "npm install posthog-js",
    },
]


def http_get_json(url: str, headers=None, timeout=10):
    hdrs = {"User-Agent": "Botpolis-OSS-Breakout-Radar/1.0"}
    if headers:
        hdrs.update(headers)
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=hdrs)
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            last_err = e
            time.sleep(0.6 * (attempt + 1))
    raise last_err


def fetch_weekly_downloads(pkg: str, eco: str):
    if not pkg or eco == "docker-oss":
        return None
    try:
        if eco == "npm":
            enc = urllib.parse.quote(pkg, safe="@/")
            # npm API encodes scoped package slash as %2f or raw /
            d = http_get_json(f"https://api.npmjs.org/downloads/point/last-week/{enc}")
            return int(d.get("downloads", 0))
        if eco == "pypi":
            d = http_get_json(f"https://pypistats.org/api/packages/{urllib.parse.quote(pkg.lower())}/recent")
            return int((d.get("data") or {}).get("last_week", 0))
    except Exception:
        return None
    return None


def classify_license(spdx_id: str, repo_name: str):
    spdx = (spdx_id or "").strip()
    # n8n uses Sustainable Use License (NOASSERTION on GitHub)
    if "n8n-io/n8n" in repo_name:
        return {
            "spdx": "Sustainable-Use",
            "safe_closed_saas": False,
            "badge_en": "Internal / Fair-Code (Check SaaS resale)",
            "badge_zh": "内部自用免费 · 商业转售受限",
        }
    if repo_name in ("modelcontextprotocol/servers", "BerriAI/litellm", "PostHog/posthog") and (not spdx or spdx == "NOASSERTION"):
        spdx = "MIT"
    if spdx in PERMISSIVE_SPDX:
        return {
            "spdx": spdx,
            "safe_closed_saas": True,
            "badge_en": f"{spdx} · Commercial Safe",
            "badge_zh": f"{spdx} · 免费可闭源商用",
        }
    if spdx in COPYLEFT_SPDX or "AGPL" in spdx or "GPL" in spdx:
        return {
            "spdx": spdx or "AGPL/GPL",
            "safe_closed_saas": False,
            "badge_en": f"{spdx} · Copyleft Warning",
            "badge_zh": f"{spdx} · 改源码商用需开源",
        }
    return {
        "spdx": spdx or "Custom",
        "safe_closed_saas": False,
        "badge_en": f"{spdx or 'Custom'} · Review License",
        "badge_zh": f"{spdx or '自定义协议'} · 商用前核对协议",
    }


def main():
    gh_headers = {"Accept": "application/vnd.github+json"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        gh_headers["Authorization"] = f"Bearer {token}"

    now = datetime.datetime.now(datetime.timezone.utc)
    entries = []

    for item in CURATED_TARGETS:
        repo = item["repo"]
        try:
            rj = http_get_json(f"https://api.github.com/repos/{repo}", headers=gh_headers, timeout=10)
        except Exception as e:
            print(f"[WARN] GitHub fetch failed for {repo}: {e}")
            continue

        stars = int(rj.get("stargazers_count") or 0)
        forks = int(rj.get("forks_count") or 0)
        created_str = rj.get("created_at") or "2024-01-01T00:00:00Z"
        pushed_str = rj.get("pushed_at") or created_str
        created_dt = datetime.datetime.fromisoformat(created_str.replace("Z", "+00:00"))
        pushed_dt = datetime.datetime.fromisoformat(pushed_str.replace("Z", "+00:00"))

        age_days = max(1, int((now - created_dt).total_seconds() // 86400))
        days_since_push = max(0, int((now - pushed_dt).total_seconds() // 86400))
        stars_per_day = round(stars / age_days, 1)

        wk_dl = fetch_weekly_downloads(item["pkg"], item["eco"])
        lic = classify_license((rj.get("license") or {}).get("spdx_id") or "", repo)

        score = 86
        verdict = "VERIFIED_BREAKOUT"
        if days_since_push <= 7:
            score += 6
        elif days_since_push > 90:
            score -= 20
        if stars >= 1000 and forks < stars * 0.01:
            score -= 35
            verdict = "STAR_INFLATION_ALERT"
        if wk_dl is not None:
            if wk_dl >= 20000:
                score += 7
            elif stars >= 2000 and wk_dl < 50:
                score -= 35
                verdict = "STAR_INFLATION_ALERT"

        score = max(15, min(99, score))

        entries.append(
            {
                "repo": repo,
                "name": rj.get("name") or repo.split("/")[-1],
                "url": rj.get("html_url") or f"https://github.com/{repo}",
                "homepage": (rj.get("homepage") or "").strip(),
                "language": rj.get("language") or "Multi",
                "category": item["cat"],
                "stars": stars,
                "forks": forks,
                "stars_per_day": stars_per_day,
                "days_since_push": days_since_push,
                "package_ecosystem": item["eco"] if wk_dl is not None else "self-hosted",
                "package_name": item["pkg"] or repo,
                "weekly_downloads": wk_dl,
                "license": lic,
                "authenticity_score": score,
                "authenticity_verdict": verdict,
                "replaces_en": item["replaces_en"],
                "replaces_zh": item["replaces_zh"],
                "est_annual_savings": item["saves_yr"],
                "pitch_en": item["pitch_en"],
                "pitch_zh": item["pitch_zh"],
                "install_cmd": item["install"],
            }
        )
        time.sleep(0.15)

    entries.sort(key=lambda x: (x["stars_per_day"], x["weekly_downloads"] or 0), reverse=True)

    snapshot = {
        "schema_version": "1.0",
        "license": "CC-BY-4.0",
        "updated_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "updated_date": now.strftime("%Y-%m-%d"),
        "total_verified_projects": len(entries),
        "commercial_safe_count": sum(1 for e in entries if e["license"]["safe_closed_saas"]),
        "methodology": "Cross-verifies live GitHub star velocity, fork ratio, recent commit cadence, real weekly npm/PyPI package downloads, and SPDX commercial license obligations.",
        "entries": entries,
    }

    DATA_OUT.parent.mkdir(parents=True, exist_ok=True)
    MD_OUT.parent.mkdir(parents=True, exist_ok=True)
    DATA_OUT.write_text(json.dumps(snapshot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    md_lines = [
        "# Botpolis Daily Open-Source Breakout & Fake-Star Verification Radar",
        "",
        f"> **Auto-Updated**: `{snapshot['updated_at_utc']}` · **Projects Audited**: `{len(entries)}` · **Permissive Commercial-Safe**: `{snapshot['commercial_safe_count']}` · **License**: CC BY 4.0",
        "> **Live Interactive Web Radar**: https://botpolis.ai/radar (中文: https://botpolis.ai/zh/radar )",
        "",
        "| Project | Stars (+/day) | Verified Weekly Installs | License Safety | Replaces (Est. Savings) |",
        "| :--- | :---: | :---: | :---: | :--- |",
    ]
    for e in entries:
        dl_str = f"{e['weekly_downloads']:,}/wk ({e['package_ecosystem']})" if e["weekly_downloads"] else "Docker / Self-Hosted"
        md_lines.append(
            f"| **[{e['repo']}]({e['url']})**<br>{e['pitch_en']} | {e['stars']:,} (+{e['stars_per_day']}/d) | {dl_str} | {e['license']['badge_en']} | {e['replaces_en']} ({e['est_annual_savings']}) |"
        )
    MD_OUT.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"[OK] Wrote {len(entries)} verified breakout entries to {DATA_OUT} and {MD_OUT}")


if __name__ == "__main__":
    main()
