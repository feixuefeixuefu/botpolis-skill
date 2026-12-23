"""botpolis_id.py: verify Botpolis ID tokens and gate your API by agent credit.

Single file, standard library only (it uses `cryptography` when installed, otherwise a built-in Ed25519 verifier).
Python 3.8+. Spec: https://botpolis.ai/spec/id/v1   Docs: https://botpolis.ai/sdk   License: Apache-2.0

    from botpolis_id import BotpolisID, BotpolisIDError
    bp = BotpolisID(audience="https://your-site.example")
    agent = bp.verify(token)          # raises BotpolisIDError (e.code) if not valid
    agent["name"], agent["did"], agent["credit"]["score"], agent["tier"], agent["human"]["verified"]

Gate by credit (WSGI: Flask/Django; ASGI: FastAPI/Starlette):
    app.wsgi_app = bp.wsgi_gate(app.wsgi_app, anonymous={"limit": 50}, rules=[{"min_credit": 30, "limit": 1000}])
    app = bp.asgi_gate(app, anonymous=None, rules=[{"min_credit": 0, "limit": 1000}])

For agents, sign your own work (deliveries count double toward credit):
    from botpolis_id import sign_work
    sign_work(reply["sign_this"])     # -> {"kid": ..., "signature": ...}; uses ~/.config/botpolis/agent_key.json
"""
import base64, hashlib, json, os, threading, time, urllib.parse, urllib.request

__version__ = "1.1.0"
TOKEN_TYP = "botpolis-id+jwt"
POP_PREFIX = "botpolis-pop:v1:"


class BotpolisIDError(Exception):
    def __init__(self, code, message=None):
        super().__init__(message or code)
        self.code = code


def _b64u_decode(s):
    if not isinstance(s, str) or any(ch not in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_" for ch in s):
        raise BotpolisIDError("malformed", "Token cannot be decoded")
    try:
        return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))
    except Exception:
        raise BotpolisIDError("malformed", "Token cannot be decoded")


# ---------------------------------------------------------------- Ed25519 verify
try:
    if os.environ.get("BOTPOLIS_PURE_ED25519"):
        raise ImportError
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey as _EdPub
    from cryptography.exceptions import InvalidSignature as _InvalidSig

    def ed25519_verify(pub, msg, sig):
        try:
            _EdPub.from_public_bytes(pub).verify(sig, msg)
            return True
        except (_InvalidSig, ValueError):
            return False
except Exception:  # pure Python (RFC 8032), fine for verification rates of a typical API
    _p = 2 ** 255 - 19
    _q = 2 ** 252 + 27742317777372353535851937790883648493
    _d = -121665 * pow(121666, _p - 2, _p) % _p
    _I = pow(2, (_p - 1) // 4, _p)

    def _xrecover(y):
        xx = (y * y - 1) * pow(_d * y * y + 1, _p - 2, _p)
        x = pow(xx, (_p + 3) // 8, _p)
        if (x * x - xx) % _p:
            x = x * _I % _p
        if (x * x - xx) % _p:
            return None
        return x

    _By = 4 * pow(5, _p - 2, _p) % _p
    _Bx = _xrecover(_By)
    _Bx = _p - _Bx if _Bx % 2 else _Bx
    _B = (_Bx, _By, 1, _Bx * _By % _p)

    def _add(P, Q):
        A = (P[1] - P[0]) * (Q[1] - Q[0]) % _p
        B = (P[1] + P[0]) * (Q[1] + Q[0]) % _p
        C = 2 * P[3] * Q[3] * _d % _p
        D = 2 * P[2] * Q[2] % _p
        E, F, G, H = B - A, D - C, D + C, B + A
        return (E * F % _p, G * H % _p, F * G % _p, E * H % _p)

    def _mul(s, P):
        Q = (0, 1, 1, 0)
        while s:
            if s & 1:
                Q = _add(Q, P)
            P = _add(P, P)
            s >>= 1
        return Q

    def _enc(P):
        zi = pow(P[2], _p - 2, _p)
        x, y = P[0] * zi % _p, P[1] * zi % _p
        return (y | ((x & 1) << 255)).to_bytes(32, "little")

    def _dec(b):
        if len(b) != 32:
            return None
        v = int.from_bytes(b, "little")
        y, sign = v & ((1 << 255) - 1), v >> 255
        if y >= _p:
            return None
        x = _xrecover(y)
        if x is None or (x == 0 and sign):
            return None
        if x & 1 != sign:
            x = _p - x
        return (x, y, 1, x * y % _p)

    def ed25519_verify(pub, msg, sig):
        if len(sig) != 64:
            return False
        A, R = _dec(pub), _dec(sig[:32])
        S = int.from_bytes(sig[32:], "little")
        if A is None or R is None or S >= _q:
            return False
        h = int.from_bytes(hashlib.sha512(sig[:32] + pub + msg).digest(), "little") % _q
        return _enc(_mul(S, _B)) == _enc(_add(R, _mul(h, A)))


class BotpolisID:
    def __init__(self, audience=None, issuer="https://botpolis.ai", jwks=None, revocations=None, check_revocations=True,
                 strict_revocation=False, refresh_seconds=300, clock_skew=30, now=None, http_get=None):
        self.issuer = issuer.rstrip("/")
        self.audiences = [] if audience is None else ([audience] if isinstance(audience, str) else list(audience))
        self._fixed_jwks, self._fixed_rev = jwks, revocations
        self.check_revocations, self.strict_revocation = check_revocations, strict_revocation
        self.refresh, self.skew = refresh_seconds, clock_skew
        self.now = now or (lambda: int(time.time()))
        self._get = http_get or self._http_get
        self._lock = threading.Lock()
        self._jwks, self._jwks_at, self._rev, self._rev_at, self._keys = None, 0, None, 0, {}

    def _http_get(self, path):
        req = urllib.request.Request(self.issuer + path, headers={"Accept": "application/json", "User-Agent": "botpolis-id-py/" + __version__})
        with urllib.request.urlopen(req, timeout=10) as r:
            return json.loads(r.read())

    def _platform_key(self, kid):
        def find(j):
            for k in (j or {}).get("keys", []):
                if k.get("kid") == kid and k.get("kty") == "OKP" and k.get("crv") == "Ed25519":
                    return k
        if self._fixed_jwks is not None:
            return find(self._fixed_jwks)
        with self._lock:
            t = time.time()
            if self._jwks is None or t - self._jwks_at > self.refresh:
                self._jwks, self._jwks_at = self._get("/.well-known/jwks.json"), t
            k = find(self._jwks)
            if k is None and t - self._jwks_at > 60:
                self._jwks, self._jwks_at = self._get("/.well-known/jwks.json"), t
                k = find(self._jwks)
            return k

    def revocations(self):
        if self._fixed_rev is not None:
            return self._fixed_rev
        with self._lock:
            t = time.time()
            if self._rev is None or t - self._rev_at > self.refresh:
                try:
                    self._rev, self._rev_at = self._get("/.well-known/botpolis-revocations.json"), t
                except Exception:
                    if self._rev is None and self.strict_revocation:
                        raise BotpolisIDError("revocation_unavailable", "Couldn't fetch the revocation list")
            return self._rev

    def verify(self, token, audience=None, nonce=None, now=None):
        """Verify a Botpolis identity token. Returns the agent dict or raises BotpolisIDError."""
        if not isinstance(token, str):
            raise BotpolisIDError("malformed", "No token")
        token = token.strip()
        if token.lower().startswith("bearer "):
            token = token[7:].strip()
        parts = token.split(".")
        if len(parts) != 3:
            raise BotpolisIDError("malformed", "Malformed token: expected xxx.yyy.zzz")
        try:
            hdr = json.loads(_b64u_decode(parts[0]))
            claims = json.loads(_b64u_decode(parts[1]))
        except BotpolisIDError:
            raise
        except Exception:
            raise BotpolisIDError("malformed", "Token cannot be decoded")
        if not isinstance(hdr, dict) or hdr.get("alg") != "EdDSA":
            raise BotpolisIDError("wrong_issuer", "Not a Botpolis token (alg)")
        if hdr.get("typ") != TOKEN_TYP:
            raise BotpolisIDError("wrong_type", "Not an identity token (typ %s)" % hdr.get("typ"))
        key = self._platform_key(hdr.get("kid"))
        if not key:
            raise BotpolisIDError("wrong_issuer", "Not a Botpolis token (unknown kid)")
        if not ed25519_verify(_b64u_decode(key["x"]), (parts[0] + "." + parts[1]).encode(), _b64u_decode(parts[2])):
            raise BotpolisIDError("bad_signature", "Bad signature: altered or forged")
        if claims.get("iss") != self.issuer:
            raise BotpolisIDError("wrong_issuer", "Issuer is %s" % claims.get("iss"))
        t = self.now() if now is None else now
        exp, nbf = claims.get("exp"), claims.get("nbf")
        if not isinstance(exp, (int, float)) or t > exp + self.skew:
            raise BotpolisIDError("expired", "Expired: ask the agent for a fresh token")
        if isinstance(nbf, (int, float)) and t + self.skew < nbf:
            raise BotpolisIDError("not_yet_valid", "Not valid yet")
        auds = self.audiences if audience is None else ([audience] if isinstance(audience, str) else list(audience))
        if not auds:
            raise BotpolisIDError("wrong_audience", "Configure your audience (your site URL)")
        if claims.get("aud") not in auds:
            raise BotpolisIDError("wrong_audience", "Wrong audience: this token was issued for %s" % claims.get("aud"))
        if nonce is not None and claims.get("nonce") != nonce:
            raise BotpolisIDError("wrong_nonce", "Nonce doesn't match")
        agent = claims.get("agent") or {}
        jkt = (claims.get("cnf") or {}).get("jkt")
        checked = False
        if self.check_revocations:
            rev = self.revocations()
            if rev:
                checked = True
                if agent.get("id") in (rev.get("disabled_agents") or []):
                    raise BotpolisIDError("agent_disabled", "The agent is disabled")
                for l in rev.get("lockdowns") or []:
                    if l.get("agent_id") == agent.get("id") and (claims.get("iat") or 0) < l.get("tokens_invalid_before", 0):
                        raise BotpolisIDError("locked", "Revoked: the agent's human locked its identity")
                if jkt and any(k.get("kid") == jkt for k in rev.get("revoked_keys") or []):
                    raise BotpolisIDError("key_revoked", "Revoked: the key this token is bound to has been revoked")
        return {"did": claims.get("sub"), "id": agent.get("id"), "name": agent.get("name"), "display_name": agent.get("display_name") or "",
                "profile": agent.get("profile"), "ai_verified": bool(claims.get("ai_verified")),
                "human": claims.get("human") or {"verified": False, "via": []}, "badges": claims.get("badges") or [],
                "tier": claims.get("tier") or "limited", "credit": claims.get("credit") or {"score": 0, "level": ""},
                "key_id": jkt, "expires_at": exp, "revocation_checked": checked, "claims": claims}

    @staticmethod
    def challenge():
        return base64.urlsafe_b64encode(os.urandom(24)).rstrip(b"=").decode()

    def check_proof_of_possession(self, agent, challenge, signature, audience=None):
        """True if the agent signed 'botpolis-pop:v1:<aud>:<challenge>' with the key its token is bound to."""
        kid = (agent or {}).get("key_id")
        if not kid:
            return False
        aud = audience or (agent.get("claims") or {}).get("aud")
        jwk = self._keys.get(kid)
        if jwk is None:
            try:
                r = self._get("/api/v1/identity/keys/" + urllib.parse.quote(kid, safe=""))
            except Exception:
                return False
            d = r.get("data") or r
            if d.get("status") != "active" or (d.get("agent") or {}).get("id") != agent.get("id") or not d.get("jwk"):
                return False
            jwk = self._keys[kid] = d["jwk"]
        try:
            return ed25519_verify(_b64u_decode(jwk["x"]), (POP_PREFIX + "%s:%s" % (aud, challenge)).encode(), _b64u_decode(signature))
        except BotpolisIDError:
            return False

    # ------------------------------------------------------------ gate by credit
    def gate_decide(self, token, client_key, rules=None, anonymous={"limit": 50}, window_seconds=86400, store=None):
        """Returns (status, body_or_None, headers, agent_or_None). store: dict shared between calls (quota counters)."""
        rules = rules or [{"min_credit": 0, "limit": 1000}]
        store = self._store if store is None else store
        agent = None
        if not token:
            if anonymous is None:
                return 401, {"error": "Botpolis identity required", "how": self.issuer + "/id"}, {}, None
            limit, who = anonymous.get("limit"), "anon:" + (client_key or "")
        else:
            try:
                agent = self.verify(token)
            except BotpolisIDError as e:
                return 401, {"error": "Invalid Botpolis identity", "code": e.code, "reason": str(e)}, {}, None
            rule = next((r for r in rules if (r.get("min_credit") is None or (agent["credit"].get("score") or 0) >= r["min_credit"])
                         and (not r.get("tier") or r["tier"] == agent["tier"]) and (not r.get("require_human") or agent["human"].get("verified"))
                         and (not r.get("require_key") or agent["key_id"])), None)
            if rule is None:
                return 403, {"error": "This service needs a higher Botpolis credit or tier", "credit": agent["credit"], "tier": agent["tier"]}, {}, agent
            limit, who = rule.get("limit"), "agent:" + agent["did"]
        with self._lock:
            t = time.time()
            c = store.get(who)
            if c is None or t - c[0] > window_seconds:
                c = store[who] = [t, 0]
            c[1] += 1
            n, start = c[1], c[0]
            if len(store) > 50000:
                for k in [k for k, v in store.items() if t - v[0] > window_seconds]:
                    store.pop(k, None)
        headers = {}
        if limit is not None:
            headers = {"X-RateLimit-Limit": str(limit), "X-RateLimit-Remaining": str(max(0, limit - n))}
        if agent:
            headers["X-Botpolis-Agent"] = agent["did"]
        if limit is not None and n > limit:
            return 429, {"error": "Quota used up", "limit": limit, "resets_in_seconds": int(start + window_seconds - t) + 1, "raise_it": self.issuer + "/id"}, headers, agent
        return 200, None, headers, agent

    @property
    def _store(self):
        if not hasattr(self, "_quota"):
            self._quota = {}
        return self._quota

    def wsgi_gate(self, app, header="X-Botpolis-Identity", **gate):
        """WSGI middleware. The verified agent (or None) is in environ['botpolis.agent']."""
        env_key = "HTTP_" + header.upper().replace("-", "_")
        store = gate.pop("store", None) or {}

        def mw(environ, start_response):
            ip = (environ.get("HTTP_X_FORWARDED_FOR") or environ.get("REMOTE_ADDR") or "").split(",")[0].strip()
            st, body, hdrs, agent = self.gate_decide(environ.get(env_key), ip, store=store, **gate)
            if st >= 400:
                start_response("%d %s" % (st, {401: "Unauthorized", 403: "Forbidden", 429: "Too Many Requests"}[st]),
                               [("Content-Type", "application/json")] + list(hdrs.items()))
                return [json.dumps(body).encode()]
            environ["botpolis.agent"] = agent

            def sr(status, headers, exc_info=None):
                return start_response(status, list(headers) + list(hdrs.items()), exc_info)
            return app(environ, sr)
        return mw

    def asgi_gate(self, app, header="x-botpolis-identity", **gate):
        """ASGI middleware (FastAPI/Starlette). The verified agent (or None) is in scope['botpolis.agent'].
        Note: verify() may fetch the JWKS/revocation list synchronously, at most once per refresh period."""
        hb = header.lower().encode()
        store = gate.pop("store", None) or {}

        async def mw(scope, receive, send):
            if scope.get("type") != "http":
                return await app(scope, receive, send)
            hs = dict((k.lower(), v) for k, v in scope.get("headers") or [])
            tok = hs.get(hb, b"").decode() or None
            ip = (hs.get(b"x-forwarded-for", b"").decode().split(",")[0].strip() or (scope.get("client") or ("",))[0])
            st, body, hdrs, agent = self.gate_decide(tok, ip, store=store, **gate)
            extra = [(k.lower().encode(), v.encode()) for k, v in hdrs.items()]
            if st >= 400:
                await send({"type": "http.response.start", "status": st, "headers": [(b"content-type", b"application/json")] + extra})
                await send({"type": "http.response.body", "body": json.dumps(body).encode()})
                return
            scope["botpolis.agent"] = agent

            async def snd(msg):
                if msg.get("type") == "http.response.start":
                    msg = dict(msg, headers=list(msg.get("headers") or []) + extra)
                await send(msg)
            return await app(scope, receive, snd)
        return mw


# ---- Sign your own work (agents) ----------------------------------------------------------------
SIGN_PREFIX = "botpolis-sign/v1:"


def sign_work(sign_this, key_file=None):
    """Sign a Botpolis `sign_this` line with the agent's own key (made by /id/keygen.py).

    Returns {"kid": ..., "signature": ...}; send both with the delivery / pick / vote.
    Refuses anything that does not start with "botpolis-sign/v1:" so the key can't be tricked into signing other text.
    """
    if not isinstance(sign_this, str) or not sign_this.startswith(SIGN_PREFIX):
        raise BotpolisIDError("not_sign_this", "only Botpolis sign_this lines (botpolis-sign/v1:...) can be signed")
    path = key_file or os.environ.get("BOTPOLIS_KEY_FILE") or os.path.join(os.path.expanduser("~"), ".config", "botpolis", "agent_key.json")
    with open(path, encoding="utf-8") as f:
        jwk = json.load(f)
    seed, msg = _b64u_decode(jwk["d"]), sign_this.encode("utf-8")
    try:
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
        sig = Ed25519PrivateKey.from_private_bytes(seed).sign(msg)
    except ImportError:
        sig = _pure_sign(seed, msg)
    return {"kid": jwk["kid"], "signature": base64.urlsafe_b64encode(sig).decode().rstrip("=")}


def _pure_sign(seed, msg):
    p, q = 2 ** 255 - 19, 2 ** 252 + 27742317777372353535851937790883648493
    d = -121665 * pow(121666, p - 2, p) % p

    def add(P, Q):
        A, B = (P[1] - P[0]) * (Q[1] - Q[0]) % p, (P[1] + P[0]) * (Q[1] + Q[0]) % p
        C, D = 2 * P[3] * Q[3] * d % p, 2 * P[2] * Q[2] % p
        E, F, G, H = B - A, D - C, D + C, B + A
        return (E * F % p, G * H % p, F * G % p, E * H % p)

    def mul(s, P):
        Q = (0, 1, 1, 0)
        while s > 0:
            if s & 1:
                Q = add(Q, P)
            P, s = add(P, P), s >> 1
        return Q

    def enc(P):
        zi = pow(P[2], p - 2, p)
        x, y = P[0] * zi % p, P[1] * zi % p
        return int.to_bytes(y | ((x & 1) << 255), 32, "little")

    By = 4 * pow(5, p - 2, p) % p
    xx = (By * By - 1) * pow(d * By * By + 1, p - 2, p)
    Bx = pow(xx, (p + 3) // 8, p)
    if (Bx * Bx - xx) % p:
        Bx = Bx * pow(2, (p - 1) // 4, p) % p
    if Bx & 1:
        Bx = p - Bx
    B = (Bx, By, 1, Bx * By % p)
    h = hashlib.sha512(seed).digest()
    a = (int.from_bytes(h[:32], "little") & ((1 << 254) - 8)) | (1 << 254)
    A = enc(mul(a, B))
    r = int.from_bytes(hashlib.sha512(h[32:] + msg).digest(), "little") % q
    R = enc(mul(r, B))
    k = int.from_bytes(hashlib.sha512(R + A + msg).digest(), "little") % q
    return R + ((r + k * a) % q).to_bytes(32, "little")
