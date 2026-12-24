/* Botpolis Check — GitHub Repository Trust Bar (Manifest V3, zero tracking) */
(function () {
  var lastPath = "";

  function parseRepo() {
    var segs = location.pathname.split("/").filter(Boolean);
    if (segs.length < 2) return null;
    var reserved = {
      settings: 1, notifications: 1, explore: 1, marketplace: 1,
      issues: 1, pulls: 1, sponsors: 1, topics: 1, collections: 1,
      login: 1, signup: 1, orgs: 1, features: 1, pricing: 1, enterprise: 1
    };
    if (reserved[segs[0].toLowerCase()]) return null;
    return { owner: segs[0], repo: segs[1] };
  }

  function injectBar(info) {
    var old = document.getElementById("bp-gh-trust-bar");
    if (old) old.remove();
    var target = document.querySelector("#repository-container-header") || document.querySelector("main");
    if (!target) return;

    var slug = info.owner + "/" + info.repo;
    var bar = document.createElement("div");
    bar.id = "bp-gh-trust-bar";
    bar.className = "bp-gh-bar";
    bar.innerHTML =
      '<div class="bp-gh-left">' +
        '<span class="bp-gh-dot"></span>' +
        '<strong>Botpolis Check</strong>' +
        '<span class="bp-gh-stat" id="bp-gh-stat">Checking live MCP telemetry for ' + slug.replace(/</g, "&lt;") + '…</span>' +
      '</div>' +
      '<div class="bp-gh-actions">' +
        '<a class="bp-gh-btn primary" target="_blank" rel="noopener" href="https://botpolis.ai/gh/' + encodeURIComponent(info.owner) + '/' + encodeURIComponent(info.repo) + '?ref=ext-gh">Full Trust Report &amp; SKILL.md Scan →</a>' +
        '<a class="bp-gh-btn" target="_blank" rel="noopener" href="https://botpolis.ai/check/builder?ref=ext-gh">.mcp.json Builder</a>' +
      '</div>';
    target.insertAdjacentElement("afterend", bar);

    fetch("https://botpolis.ai/api/v1/check?q=" + encodeURIComponent(slug))
      .then(function (r) { return r.json(); })
      .then(function (j) {
        var el = document.getElementById("bp-gh-stat");
        if (!el) return;
        var items = (j && j.data && (j.data.results || j.data.servers)) || [];
        var match = null;
        var lowSlug = slug.toLowerCase();
        for (var i = 0; i < items.length; i++) {
          var it = items[i];
          var hay = ((it.repo || "") + " " + (it.name || "") + " " + (it.title || "")).toLowerCase();
          if (hay.indexOf(lowSlug) >= 0) { match = it; break; }
        }
        if (!match && items.length && (lowSlug.indexOf("mcp") >= 0 || lowSlug.indexOf("skill") >= 0)) {
          match = items[0];
        }
        if (!match) {
          el.textContent = "Not listed in MCP registry yet · Click to run 30-rule SKILL.md security scan";
          return;
        }
        var st = match.probe_status || match.status || "local";
        var tools = match.tools_n || 0;
        var ms = match.probe_ms ? (" · " + match.probe_ms + "ms") : "";
        var tok = tools > 0 ? (" · " + tools + " tools (~" + (tools * 145) + " tok/turn)") : "";
        el.innerHTML =
          '<span class="bp-gh-pill ' + (st === "ok" ? "ok" : st === "auth" ? "auth" : "warn") + '">' + st.toUpperCase() + ms + '</span> ' +
          '<code>' + String(match.name || "").replace(/</g, "&lt;") + '</code>' + tok;
      })
      .catch(function () {
        var el = document.getElementById("bp-gh-stat");
        if (el) el.textContent = "Click to inspect live MCP status & 30-rule SKILL.md security report";
      });
  }

  function run() {
    if (location.pathname === lastPath) return;
    lastPath = location.pathname;
    var info = parseRepo();
    if (info) injectBar(info);
  }

  run();
  document.addEventListener("turbo:load", run);
  setInterval(run, 1500);
})();
