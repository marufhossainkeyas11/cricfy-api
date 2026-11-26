from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fetcher import fetch_matches

app = FastAPI(
    title="Cricfy Private API",
    description="Personal proxy for hamyra.xyz match data",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # lock down to your domains later
    allow_methods=["GET"],
    allow_headers=["*"],
)


@app.get("/matches")
async def get_matches(
    category: str | None = Query(None, description="Filter: Cricket | Football"),
    live_only: bool = Query(False, description="Return only live matches"),
):
    try:
        data = await fetch_matches()
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    matches = data.get("matches", [])

    if category:
        matches = [m for m in matches if m.get("category", "").lower() == category.lower()]
    if live_only:
        matches = [m for m in matches if m.get("live")]

    return {**data, "matches": matches, "match_count": len(matches)}


@app.get("/matches/{match_id}")
async def get_match(match_id: str):
    try:
        data = await fetch_matches()
    except Exception as e:
        raise HTTPException(status_code=502, detail=str(e))

    match = next((m for m in data["matches"] if m["id"] == match_id), None)
    if not match:
        raise HTTPException(status_code=404, detail=f"Match '{match_id}' not found")
    return match


@app.get("/health")
async def health():
    return {"status": "ok"}
