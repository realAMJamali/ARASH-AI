import aiosqlite
from .config import DATABASE_PATH, MAX_HISTORY

CREATE_SQL = """
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id TEXT NOT NULL,
    user_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK(role IN ('user','assistant')),
    content TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX IF NOT EXISTS idx_conversations_user
ON conversations(chat_id, user_id, id);
"""

async def initialize():
    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.executescript(CREATE_SQL)
        await db.commit()

async def add_message(chat_id, user_id, role, content):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "INSERT INTO conversations(chat_id,user_id,role,content) VALUES(?,?,?,?)",
            (str(chat_id), str(user_id), role, content)
        )
        await db.commit()
        # Keep a bounded rolling history for each private conversation.
        await db.execute("""
            DELETE FROM conversations
            WHERE chat_id=? AND user_id=? AND id NOT IN (
                SELECT id FROM conversations
                WHERE chat_id=? AND user_id=?
                ORDER BY id DESC LIMIT ?
            )
        """, (str(chat_id), str(user_id), str(chat_id), str(user_id), MAX_HISTORY))
        await db.commit()

async def get_history(chat_id, user_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        cursor = await db.execute(
            "SELECT role,content FROM conversations WHERE chat_id=? AND user_id=? ORDER BY id",
            (str(chat_id), str(user_id))
        )
        rows = await cursor.fetchall()
        await cursor.close()
    return [{"role": role, "content": content} for role, content in rows]

async def clear_history(chat_id, user_id):
    async with aiosqlite.connect(DATABASE_PATH) as db:
        await db.execute(
            "DELETE FROM conversations WHERE chat_id=? AND user_id=?",
            (str(chat_id), str(user_id))
        )
        await db.commit()
