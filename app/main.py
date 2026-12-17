import hmac, os
from pathlib import Path
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from .engine import load_model
from .store import Blocked, Conflict, NotFound, Store

ROOT = Path(__file__).resolve().parents[1]

class NewLead(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    text: str = Field(min_length=3, max_length=2000)
    consent: bool = False
    external_id: str | None = Field(None, max_length=120)
class Approve(BaseModel): text: str | None = Field(None, max_length=2000)
class Skip(BaseModel): hours: float = Field(gt=0, le=720)

def create_app(db=None, key=None, demo=None):
    key = key if key is not None else os.getenv("SECOND_RING_KEY", "")
    demo = demo if demo is not None else os.getenv("SECOND_RING_DEMO") == "1"
    if not key and not demo: raise RuntimeError("Set SECOND_RING_KEY, or SECOND_RING_DEMO=1 to try it locally.")
    store = Store(db or os.getenv("SECOND_RING_DB", ROOT / "second_ring.db"), load_model())
    app = FastAPI(title="Second Ring", description="Reads enquiries, drafts replies, and waits for a person.")
    app.state.store = store

    def allowed(x_api_key: str = Header("")):
        if key and not hmac.compare_digest(x_api_key.encode(), key.encode()): raise HTTPException(401, "Wrong or missing X-API-Key")
    guard = [Depends(allowed)]

    @app.exception_handler(NotFound)
    async def nf(_: Request, e): return JSONResponse({"detail": str(e)}, 404)
    @app.exception_handler(Conflict)
    async def cf(_: Request, e): return JSONResponse({"detail": str(e)}, 409)
    @app.exception_handler(Blocked)
    async def bl(_: Request, e): return JSONResponse({"detail": "The message was blocked", "reasons": e.reasons}, 422)

    @app.get("/api/health")
    def health(): return {"ok": True, "app": "second-ring", "demo": demo}
    @app.get("/api/state", dependencies=guard)
    def state(): return store.state()
    @app.post("/api/leads", dependencies=guard, status_code=201)
    def add(b: NewLead):
        lead_id, new = store.add(b.name.strip(), b.text.strip(), b.consent, b.external_id); return {"id": lead_id, "new": new}
    @app.post("/api/leads/{lead_id}/approve", dependencies=guard)
    def approve(lead_id: int, b: Approve): store.approve(lead_id, b.text); return {"ok": True}
    @app.post("/api/leads/{lead_id}/reply", dependencies=guard)
    def reply(lead_id: int): store.stop(lead_id, "replied", "Customer replied"); return {"ok": True}
    @app.post("/api/leads/{lead_id}/book", dependencies=guard)
    def book(lead_id: int): store.stop(lead_id, "booked", "Visit booked"); return {"ok": True}
    if demo:
        @app.post("/api/skip", dependencies=guard)
        def skip(b: Skip): store.skip(b.hours * 3600); return {"ok": True}
    app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")
    return app
