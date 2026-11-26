import httpx
from datetime import datetime
from typing import Any

TOKEN_URL = "https://edge.hamyra.xyz/auth/token"
MATCHES_URL = "https://edge.hamyra.xyz/cricfy/matches"

HEADERS = {
    "Host": "edge.hamyra.xyz",
    "Connection": "keep-alive",
    "sec-ch-ua-platform": '"Android"',
    "User-Agent": (
        "Mozilla/5.0 (Linux; Android 14; 22071219AI Build/UP1A.231005.007)"
        " AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.6778.135 Mobile"
        " Safari/537.36"
    ),
    "Accept": "application/json, text/plain, */*",
    "sec-ch-ua": '"Chromium";v="131", "Not_A Brand";v="24", "Android WebView";v="131"',
    "sec-ch-ua-mobile": "?1",
    "Origin": "https://www.hamyra.xyz",
    "X-Requested-With": "mark.via.gp",
    "Sec-Fetch-Site": "same-site",
    "Sec-Fetch-Mode": "cors",
    "Sec-Fetch-Dest": "empty",
    "Referer": "https://www.hamyra.xyz/",
    "Accept-Encoding": "gzip, deflate, br",
    "Accept-Language": "en-GB,en-US;q=0.9,en;q=0.8",
}


def _extract_token(payload: Any) -> str | None:
    if isinstance(payload, str):
        return payload.strip() or None
    if isinstance(payload, dict):
        for key in ("token", "access_token", "accessToken", "jwt"):
            val = payload.get(key)
            if isinstance(val, str) and val.strip():
                return val.strip()
        if "data" in payload:
            return _extract_token(payload["data"])
    return None


def _kickoff_dt(match: dict) -> datetime:
    raw = match.get("kickoffAt") or match.get("startTime") or ""
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return datetime.max


def _sort_matches(raw: dict) -> dict:
    matches = raw.get("matches", [])
    live = sorted([m for m in matches if m.get("live")], key=_kickoff_dt)
    upcoming = sorted([m for m in matches if not m.get("live")], key=_kickoff_dt)
    for m in live:
        m.setdefault("status", "LIVE")
    for m in upcoming:
        m.setdefault("status", "upcoming")
        m.setdefault("live", False)
    return {**raw, "matches": live + upcoming}


async def fetch_matches() -> dict:
    async with httpx.AsyncClient(
        timeout=15,
        follow_redirects=True,
        verify=False,  # some edge servers have cert chain issues
    ) as client:
        token_res = await client.get(TOKEN_URL, headers=HEADERS)
        token_res.raise_for_status()
        token = _extract_token(token_res.json())
        if not token:
            raise ValueError(f"Token not found in response: {token_res.text[:200]}")

        matches_res = await client.get(
            MATCHES_URL,
            headers={
                **HEADERS,
                "Pragma": "no-cache",
                "Cache-Control": "no-cache",
                "authorization": f"Bearer {token}",
            },
        )
        matches_res.raise_for_status()
        return _sort_matches(matches_res.json())
