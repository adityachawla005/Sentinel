from __future__ import annotations
import json
import aiosqlite
from datetime import datetime
from .models import DetectionEvent, ScanResult

DB_PATH = "sentinel.db"


async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                data TEXT NOT NULL
            )
        """)
        await db.commit()


async def save_event(event: DetectionEvent):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT INTO events (id, timestamp, data) VALUES (?, ?, ?)",
            (event.id, event.timestamp.isoformat(), event.model_dump_json())
        )
        await db.commit()


async def get_recent_events(limit: int = 50) -> list[DetectionEvent]:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute(
            "SELECT data FROM events ORDER BY timestamp DESC LIMIT ?", (limit,)
        ) as cursor:
            rows = await cursor.fetchall()
    events = []
    for row in rows:
        try:
            events.append(DetectionEvent.model_validate_json(row[0]))
        except Exception:
            pass
    return events


async def get_stats() -> dict:
    async with aiosqlite.connect(DB_PATH) as db:
        async with db.execute("SELECT COUNT(*) FROM events") as cursor:
            total_scanned = (await cursor.fetchone())[0]
        async with db.execute(
            "SELECT COUNT(*) FROM events WHERE data LIKE '%\"action\":\"block\"%'"
        ) as cursor:
            total_blocked = (await cursor.fetchone())[0]
        async with db.execute(
            "SELECT COUNT(*) FROM events WHERE data LIKE '%\"action\":\"redact\"%'"
        ) as cursor:
            total_redacted = (await cursor.fetchone())[0]
    return {
        "total_scanned": total_scanned,
        "total_flagged": total_blocked + total_redacted,
        "total_blocked": total_blocked,
        "total_redacted": total_redacted,
    }
