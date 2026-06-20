import sqlite3
import json
from datetime import datetime
from typing import Optional


class ConversationStore:
    def __init__(self, db_path: str = "conversations.db"):
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_db()

    def _init_db(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                messages TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        self.conn.commit()

    def save_conversation(self, title: str, messages: list) -> int:
        cursor = self.conn.execute(
            "INSERT INTO conversations (title, messages) VALUES (?, ?)",
            (title, json.dumps(messages)),
        )
        self.conn.commit()
        return cursor.lastrowid

    def get_conversations(self) -> list:
        cursor = self.conn.execute(
            "SELECT id, title, created_at FROM conversations ORDER BY created_at DESC"
        )
        return [{"id": r[0], "title": r[1], "created_at": r[2]} for r in cursor.fetchall()]

    def get_conversation(self, conv_id: int) -> Optional[dict]:
        cursor = self.conn.execute(
            "SELECT title, messages FROM conversations WHERE id = ?", (conv_id,)
        )
        row = cursor.fetchone()
        if row:
            return {"title": row[0], "messages": json.loads(row[1])}
        return None

    def delete_conversation(self, conv_id: int):
        self.conn.execute("DELETE FROM conversations WHERE id = ?", (conv_id,))
        self.conn.commit()
