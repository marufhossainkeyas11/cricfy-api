from fastapi import FastAPI, HTTPException, Query, Header
from fastapi.middleware.cors import CORSMiddleware
import os, time

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

_cache = {"data": None, "updated_at": 0}
CACHE_SECRET = os.environ.get("CACHE_SECRET", "changeme")


@app.post("/cache/update")
async def update_cache(payload: dict, x_secret: str = Header(...)):
    if x_secret != CACHE_SECRET:
        raise HTTPException(status_code=401, detail="bad secret")
    _cache["data"] = payload
    _cache["updated_at"] = time.time()
    return {"ok": True, "match_count": len(payload.get("matches", []))}


@app.get("/matches")
async def get_matches(
    category: str | None = Query(None),
    live_only: bool = Query(False),
):
    if not _cache["data"]:
        raise HTTPException(status_code=503, detail="cache empty, pusher not running")
    
    matches = _cache["data"].get("matches", [])
    if category:
        matches = [m for m in matches if m.get("category", "").lower() == category.lower()]
    if live_only:
        matches = [m for m in matches if m.get("live")]
    
    return {**_cache["data"], "matches": matches, "match_count": len(matches)}


@app.get("/matches/{match_id}")
async def get_match(match_id: str):
    if not _cache["data"]:
        raise HTTPException(status_code=503, detail="cache empty")
    match = next((m for m in _cache["data"]["matches"] if m["id"] == match_id), None)
    if not match:
        raise HTTPException(status_code=404, detail=f"Match '{match_id}' not found")
    return match


@app.get("/health")
async def health():
    age = int(time.time() - _cache["updated_at"]) if _cache["updated_at"] else -1
    return {"status": "ok", "cache_age_seconds": age}
