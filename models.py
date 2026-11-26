from pydantic import BaseModel
from typing import Optional

class Team(BaseModel):
    name: str
    logo: str

class DrmKeys(BaseModel):
    # arbitrary KID:key pairs
    class Config:
        extra = "allow"

class Source(BaseModel):
    label: str
    type: str  # "hls" | "dash"
    url: str
    referer: Optional[str] = ""
    drmKeys: Optional[dict[str, str]] = None

class Match(BaseModel):
    id: str
    title: str
    league: str
    category: str
    teamA: Team
    teamB: Team
    image: str
    kickoffAt: Optional[str] = None
    live: bool
    status: str
    sources: list[Source]

class MatchesResponse(BaseModel):
    version: int
    updated_at: str
    match_count: int
    matches: list[Match]
