# Basic isolated smoke test for the database module.
import asyncio
import tempfile
from pathlib import Path
from app import database

async def main():
    original = database.DATABASE_PATH
    try:
        with tempfile.TemporaryDirectory() as temp:
            database.DATABASE_PATH = Path(temp) / "test.sqlite3"
            await database.initialize()
            await database.add_message(1, 2, "user", "سلام")
            await database.add_message(1, 2, "assistant", "درود")
            history = await database.get_history(1, 2)
            assert len(history) == 2
            assert history[0]["content"] == "سلام"
            await database.clear_history(1, 2)
            assert await database.get_history(1, 2) == []
    finally:
        database.DATABASE_PATH = original

if __name__ == "__main__":
    asyncio.run(main())
