"""Optional xAI chat client with explicit SQLite conversation persistence.

Chat storage is local to the operator-selected database. Do not store secrets or
sensitive personal information in prompts or public artifacts.
"""
from __future__ import annotations

import os
import sqlite3
from datetime import datetime, timezone
from pathlib import Path


class ChatStore:
    def __init__(self, database: str | Path = "chat_history.db"):
        self.database = str(database)
        with self._connect() as db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS chats (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    session_id TEXT NOT NULL,
                    timestamp TEXT NOT NULL,
                    role TEXT NOT NULL CHECK(role IN ('system','user','assistant')),
                    content TEXT NOT NULL
                )
            """)
            db.execute("CREATE INDEX IF NOT EXISTS idx_chats_session_time ON chats(session_id, timestamp, id)")

    def _connect(self):
        db = sqlite3.connect(self.database, timeout=10)
        db.execute("PRAGMA journal_mode=WAL")
        db.execute("PRAGMA busy_timeout=10000")
        return db

    def append(self, session_id: str, role: str, content: str) -> None:
        if not session_id or role not in {"system", "user", "assistant"}:
            raise ValueError("session_id and a supported role are required")
        if not isinstance(content, str):
            raise TypeError("message content must be text")
        stamp = datetime.now(timezone.utc).isoformat()
        with self._connect() as db:
            db.execute(
                "INSERT INTO chats(session_id,timestamp,role,content) VALUES(?,?,?,?)",
                (session_id, stamp, role, content),
            )

    def history(self, session_id: str) -> list[dict[str, str]]:
        with self._connect() as db:
            rows = db.execute(
                "SELECT role, content FROM chats WHERE session_id=? ORDER BY id",
                (session_id,),
            ).fetchall()
        return [{"role": role, "content": content} for role, content in rows]


class XAIChatClient:
    """Provider adapter. Importing this module does not make a network request."""

    def __init__(self, store: ChatStore, api_key: str | None = None, model: str | None = None):
        self.store = store
        self.api_key = api_key or os.environ.get("XAI_API_KEY")
        self.model = model or os.environ.get("XAI_MODEL")
        if not self.api_key:
            raise RuntimeError("XAI_API_KEY is required")
        if not self.model:
            raise RuntimeError("Set XAI_MODEL to a model enabled for your xAI account")
        try:
            from xai_sdk import Client
        except ImportError as exc:
            raise RuntimeError("Install the optional dependency: pip install -e '.[xai]'") from exc
        self.client = Client(api_key=self.api_key)

    def send(self, session_id: str, user_text: str, system_text: str | None = None) -> str:
        if system_text and not self.store.history(session_id):
            self.store.append(session_id, "system", system_text)
        self.store.append(session_id, "user", user_text)
        messages = self.store.history(session_id)
        response = self.client.chat.completions.create(model=self.model, messages=messages)
        answer = response.choices[0].message.content
        if not isinstance(answer, str):
            raise RuntimeError("xAI response did not contain text content")
        self.store.append(session_id, "assistant", answer)
        return answer
