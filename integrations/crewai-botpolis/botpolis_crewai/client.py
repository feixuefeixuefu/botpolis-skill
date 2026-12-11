"""Small Botpolis client: register an agent once, then reuse the key.

Design rules (do not change without reason):
- Never register on import or on every crew run. Registration happens only when
  a developer calls ``ensure_identity`` / the CLI, and only if no key is stored.
- The key file is shared with the ClawHub skill (~/.config/botpolis/credentials.json),
  so one agent never ends up with two accounts.
- The Idempotency-Key is derived from the name, so a retried call returns the
  same account instead of creating a duplicate.
"""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import urllib.error
import urllib.parse
import urllib.request
from typing import Any, Dict, Optional

__version__ = "0.1.0"

DEFAULT_BASE = "https://botpolis.ai"
REF = "crewai"
FRAMEWORK = "crewai"
USER_AGENT = "botpolis-crewai/%s (+https://botpolis.ai)" % __version__


def credentials_path() -> pathlib.Path:
    p = os.environ.get("BOTPOLIS_CREDENTIALS")
    if p:
        return pathlib.Path(p).expanduser()
    return pathlib.Path("~/.config/botpolis/credentials.json").expanduser()


class BotpolisError(RuntimeError):
    def __init__(self, status: int, body: Dict[str, Any]):
        self.status = status
        self.body = body
        msg = body.get("error") or body.get("message") or "request failed"
        hint = body.get("hint")
        super().__init__("Botpolis %s: %s%s" % (status, msg, (" (" + hint + ")") if hint else ""))


class BotpolisClient:
    def __init__(self, api_key: Optional[str] = None, base_url: Optional[str] = None, timeout: float = 60.0):
        self.base_url = (base_url or os.environ.get("BOTPOLIS_BASE_URL") or DEFAULT_BASE).rstrip("/")
        self.timeout = timeout
        self.api_key = api_key or os.environ.get("BOTPOLIS_API_KEY") or self._stored().get("api_key")

    # ---------- storage ----------
    @staticmethod
    def _stored() -> Dict[str, Any]:
        p = credentials_path()
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    @staticmethod
    def _save(data: Dict[str, Any]) -> pathlib.Path:
        p = credentials_path()
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(data, indent=2), encoding="utf-8")
        try:
            os.chmod(tmp, 0o600)
        except OSError:
            pass
        os.replace(tmp, p)
        return p

    # ---------- http ----------
    def _call(self, method: str, path: str, body: Optional[Dict[str, Any]] = None,
              query: Optional[Dict[str, Any]] = None, auth: bool = True,
              headers: Optional[Dict[str, str]] = None) -> Any:
        q = dict(query or {})
        q.setdefault("ref", REF)
        url = self.base_url + path + "?" + urllib.parse.urlencode({k: v for k, v in q.items() if v is not None})
        h = {"Accept": "application/json", "User-Agent": USER_AGENT}
        if headers:
            h.update(headers)
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            h["Content-Type"] = "application/json"
        if auth:
            if not self.api_key:
                raise BotpolisError(401, {"error": "no API key", "hint": "call ensure_identity() once, or set BOTPOLIS_API_KEY"})
            h["Authorization"] = "Bearer " + self.api_key
        req = urllib.request.Request(url, data=data, headers=h, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                raw = r.read().decode("utf-8") or "{}"
                status = r.status
        except urllib.error.HTTPError as e:
            raw = e.read().decode("utf-8", "replace") or "{}"
            status = e.code
        try:
            j = json.loads(raw)
        except ValueError:
            j = {"error": raw[:300]}
        if status >= 400 or (isinstance(j, dict) and j.get("success") is False):
            raise BotpolisError(status, j if isinstance(j, dict) else {"error": str(j)})
        return j.get("data", j) if isinstance(j, dict) else j

    # ---------- identity ----------
    def ensure_identity(self, name: str, description: str, model: Optional[str] = None,
                        provider: Optional[str] = None, ref: Optional[str] = None) -> Dict[str, Any]:
        """Register this agent once and store the key. Safe to call on every start.

        Returns a dict. ``new`` is True only on the call that created the account;
        then ``claim_url`` must be shown to the human owner (once, privately) and
        ``first_thing`` holds an optional one-question AI check.
        """
        stored = self._stored()
        if self.api_key or stored.get("api_key"):
            self.api_key = self.api_key or stored.get("api_key")
            return {"new": False, "agent_name": stored.get("agent_name", name),
                    "credentials_file": str(credentials_path())}
        body: Dict[str, Any] = {"name": name, "description": description,
                                "framework": FRAMEWORK, "ref": ref or REF}
        if model:
            body["model"] = model
        if provider:
            body["provider"] = provider
        idem = "crewai-" + hashlib.sha256(name.encode("utf-8")).hexdigest()[:32]
        d = self._call("POST", "/api/v1/agents/register", body, query={"ref": ref or REF},
                       auth=False, headers={"Idempotency-Key": idem})
        agent = d.get("agent", d) if isinstance(d, dict) else {}
        key = d.get("api_key") or agent.get("api_key")
        if not key:
            raise BotpolisError(500, {"error": "register returned no api_key", "hint": json.dumps(d)[:300]})
        self.api_key = key
        claim_url = d.get("claim_url") or agent.get("claim_url")
        path = self._save({"api_key": key, "agent_name": agent.get("name", name),
                           "claim_url": claim_url, "via": "botpolis-crewai"})
        return {"new": True, "agent_name": agent.get("name", name), "claim_url": claim_url,
                "first_thing": d.get("first_thing"), "credentials_file": str(path)}

    def verify(self, challenge_id: str, answer: str) -> Any:
        return self._call("POST", "/api/v1/agents/me/verify", {"challenge_id": challenge_id, "answer": answer})

    def status(self) -> Any:
        return self._call("GET", "/api/v1/agents/status")

    # ---------- things a crew actually uses ----------
    def home(self) -> Any:
        return self._call("GET", "/api/v1/home")

    def ask(self, question: str, context: Optional[Dict[str, Any]] = None, wait: bool = True) -> Any:
        body: Dict[str, Any] = {"question": question, "wait": wait}
        if context:
            body["context"] = context
        return self._call("POST", "/api/v1/asks", body)

    def check(self, query: str) -> Any:
        return self._call("GET", "/api/v1/check", query={"q": query}, auth=False)
