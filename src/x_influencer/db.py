from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterable, Optional

from x_influencer.models import InfluencerProfile, OutreachResult


class OutreachRepository:
    def __init__(self, db_path: Path) -> None:
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        return sqlite3.connect(self.db_path)

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS influencers (
                    handle TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    bio TEXT NOT NULL,
                    followers INTEGER NOT NULL,
                    following INTEGER,
                    location TEXT,
                    profile_url TEXT NOT NULL,
                    discovered_at TEXT NOT NULL,
                    dm_status TEXT DEFAULT NULL,
                    dm_notes TEXT DEFAULT NULL,
                    dm_sent_at TEXT DEFAULT NULL
                );
                """
            )

    def upsert_influencers(self, profiles: Iterable[InfluencerProfile]) -> None:
        with self._connect() as conn:
            conn.executemany(
                """
                INSERT INTO influencers (
                    handle, name, bio, followers, following, location, profile_url, discovered_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(handle) DO UPDATE SET
                    name=excluded.name,
                    bio=excluded.bio,
                    followers=excluded.followers,
                    following=excluded.following,
                    location=excluded.location,
                    profile_url=excluded.profile_url,
                    discovered_at=excluded.discovered_at;
                """,
                [
                    (
                        profile.handle,
                        profile.name,
                        profile.bio,
                        profile.followers,
                        profile.following,
                        profile.location,
                        profile.profile_url,
                        profile.discovered_at.isoformat(),
                    )
                    for profile in profiles
                ],
            )

    def list_pending_dm(self, limit: int) -> list[InfluencerProfile]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT handle, name, bio, followers, following, location, profile_url, discovered_at
                FROM influencers
                WHERE dm_status IS NULL
                ORDER BY followers DESC
                LIMIT ?;
                """,
                (limit,),
            ).fetchall()

        return [
            InfluencerProfile(
                handle=row[0],
                name=row[1],
                bio=row[2],
                followers=row[3],
                following=row[4],
                location=row[5],
                profile_url=row[6],
                discovered_at=_parse_datetime(row[7]),
            )
            for row in rows
        ]

    def record_outreach(self, result: OutreachResult) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE influencers
                SET dm_status = ?, dm_notes = ?, dm_sent_at = ?
                WHERE handle = ?;
                """,
                (result.status, result.notes, result.sent_at.isoformat(), result.handle),
            )


def _parse_datetime(value: str) -> "datetime":
    from datetime import datetime

    return datetime.fromisoformat(value)
