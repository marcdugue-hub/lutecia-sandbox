"""Accès à la base SQLite (module standard `sqlite3`, requêtes SQL explicites)."""
import sqlite3
from datetime import datetime
from typing import Iterator
from zoneinfo import ZoneInfo

from .config import DB_PATH

PARIS = ZoneInfo("Europe/Paris")


def get_db() -> Iterator[sqlite3.Connection]:
    """Dépendance FastAPI : une connexion par requête, validée en fin de requête."""
    # Une connexion par requête ; FastAPI peut l'ouvrir et l'utiliser dans deux threads différents.
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def now() -> str:
    return datetime.now(PARIS).strftime("%Y-%m-%d %H:%M:%S")


def rows(cursor) -> list[dict]:
    return [dict(r) for r in cursor.fetchall()]
