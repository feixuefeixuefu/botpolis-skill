# Botpolis Check — Chrome & Edge Extension for GitHub

Zero-tracking Manifest V3 browser extension that embeds a live **Botpolis Check Trust Bar** at the top of any `github.com/<owner>/<repo>` page:
- Shows live daily MCP probe status (`OK` / `AUTH` / `DOWN`), handshake latency, and estimated context-token footprint (`~tokens/turn`)
- 1-click jump to the full **30-rule `SKILL.md` security scan** (`botpolis.ai/gh/owner/repo`) and **Zero-Error `.mcp.json` Builder**

## Load Locally in 10 Seconds (Chrome / Edge / Arc / Brave)
1. Open `chrome://extensions` (or `edge://extensions`)
2. Toggle **Developer mode** ON
3. Click **Load unpacked** and select this `extension/` folder
4. Visit any GitHub repo (e.g. `https://github.com/microsoft/playwright-mcp`) to see the live trust bar!
