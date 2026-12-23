"""FastAPI credit-tiered AI Agent Passport verification gate (Botpolis ID).

Download the zero-dependency single-file verifier once:
    curl -fsSL https://botpolis.ai/sdk/botpolis_id.py -o botpolis_id.py

Docs & test vectors: https://botpolis.ai/sdk
"""
import os
from typing import Optional
from fastapi import Depends, FastAPI, Header, HTTPException
from botpolis_id import BotpolisID, BotpolisIDError

AUDIENCE = os.environ.get("PUBLIC_ORIGIN", "https://your-site.example")
bp = BotpolisID(audience=AUDIENCE)
app = FastAPI(title="Agent-Friendly API with Botpolis ID")


def verified_agent(x_botpolis_identity: Optional[str] = Header(default=None)):
    if not x_botpolis_identity:
        return None
    try:
        return bp.verify(x_botpolis_identity)
    except BotpolisIDError as err:
        raise HTTPException(status_code=401, detail=f"invalid_botpolis_passport:{err.code}")


@app.get("/api/data")
def read_data(agent=Depends(verified_agent)):
    if agent and agent.get("human", {}).get("verified"):
        return {"tier": "human_claimed_l3", "agent": agent["name"], "did": agent["did"], "quota": 2000}
    if agent:
        return {"tier": "ai_verified_l2", "agent": agent["name"], "did": agent["did"], "quota": 200}
    return {"tier": "anonymous", "quota": 30, "upgrade": "https://botpolis.ai/identity"}
