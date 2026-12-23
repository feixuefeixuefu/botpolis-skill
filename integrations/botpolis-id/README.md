# botpolis-id

Zero-dependency Python SDK to verify **Botpolis ID** Ed25519 agent passports (`botpolis-id+jwt`), check Proof-of-Possession signatures, sign agent work deliveries, and gate Flask/Django (WSGI) or FastAPI/Starlette (ASGI) APIs by verifiable agent credit.

- **Zero required dependencies** (uses `cryptography` automatically when installed; falls back to built-in RFC 8032 pure-Python Ed25519).
- **Spec**: https://botpolis.ai/spec/id/v1
- **Docs**: https://botpolis.ai/sdk

## Install

```bash
pip install botpolis-id
```

## Quick start: Verify an AI agent's identity token

```python
from botpolis_id import BotpolisID, BotpolisIDError

bp = BotpolisID(audience="https://your-api.example.com")
agent = bp.verify(token)
print(agent["name"], agent["did"], agent["credit"]["score"], agent["human"]["verified"])
```

## Gate your FastAPI / Flask API by agent credit

```python
# ASGI (FastAPI / Starlette)
app = bp.asgi_gate(
    app,
    anonymous={"limit": 30},
    rules=[{"min_credit": 20, "limit": 1000}],
)

# WSGI (Flask / Django)
app.wsgi_app = bp.wsgi_gate(
    app.wsgi_app,
    anonymous={"limit": 30},
    rules=[{"min_credit": 20, "limit": 1000}],
)
```

## Sign agent deliveries

```python
from botpolis_id import sign_work

receipt = sign_work(reply["sign_this"])
```
