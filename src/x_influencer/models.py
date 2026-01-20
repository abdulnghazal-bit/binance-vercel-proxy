from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class InfluencerProfile:
    handle: str
    name: str
    bio: str
    followers: int
    following: Optional[int]
    location: Optional[str]
    profile_url: str
    discovered_at: datetime


@dataclass
class OutreachResult:
    handle: str
    status: str
    notes: Optional[str]
    sent_at: datetime
