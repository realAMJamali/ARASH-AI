import asyncio
import logging
import aiohttp
from .config import (
    BALE_TOKEN, BOT_NAME, MAX_CONCURRENT_GENERATIONS, REQUEST_TIMEOUT
)
from .database import initialize, add_message, get_history, clear_history
from .ollama_client import check_ollama, generate_reply, OllamaError
from .bale_client import BaleClient, BaleAPIError
from .ui import MAIN_KEYBOARD, welcome_text, HELP_TEXT, ABOUT_TEXT

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)
log = logging.getLogger("bale-qwen-chat")
generation_slots = asyncio.Semaphore(MAX_CONCURRENT_GENERATIONS)

def get_message(update):
    return update.get("message") or update.get("edited_message")

def get_user_and_chat(message):
    chat_id = message.get("chat", {}).get("id")
    user_id = message.get("from", {}).get("id", chat_id)
    return chat_id, user_id

async def safe_send(bot, chat_id, text, keyboard=True):
    # Bale message length can vary by client; keep chunks comfortably bounded.
    chunks = [text[i:i+3800] for i in range(0, len(text), 3800)] or ["…"]
    result = None
    for i, chunk in enumerate(chunks):
        result = await bot.send_message(
            chat_id, chunk,
            reply_markup=MAIN_KEYBOARD if keyboard and i == len(chunks)-1 else None
        )
    return result

async def handle_message(bot, session, update):
    message = get_message(update)
    if not message:
        return
    chat_id, user_id = get_user_and_chat(message)
    if chat_id is None:
        return
    text = (message.get("text") or "").strip()
    if not text:
        await safe_send(bot, chat_id, "فعلاً فقط پیام متنی رو می‌تونم پردازش کنم. ✍️")
        return

    normalized = text.casefold()
    if normalized in ("/start", "شروع", "سلام"):
        first_name = (message.get("from") or {}).get("first_name", "")
        await safe_send(bot, chat_id, welcome_text(first_name))
        return
    if normalized in ("/help", "راهنما", "ℹ️ راهنما"):
        await safe_send(bot, chat_id, HELP_TEXT)
        return
    if normalized in ("/about", "🧠 درباره دستیار", "درباره دستیار"):
        await safe_send(bot, chat_id, ABOUT_TEXT)
        return
    if normalized in ("/new", "💬 گفت‌وگوی تازه", "گفت‌وگوی تازه",
                      "/reset", "/clear", "🧹 پاک‌کردن گفتگو", "پاک‌کردن گفتگو"):
        await clear_history(chat_id, user_id)
        await safe_send(bot, chat_id, "گفت‌وگوی تازه آماده‌ست. 🌱\nاز چی شروع کنیم؟")
        return
    if normalized in ("/id", "/myid"):
        await safe_send(bot, chat_id, f"شناسه کاربری: {user_id}")
        return
    if text.startswith("/"):
        await safe_send(bot, chat_id, "این دستور رو نمی‌شناسم. از دکمه «راهنما» استفاده کن.")
        return

    await add_message(chat_id, user_id, "user", text)
    history = await get_history(chat_id, user_id)
    try:
        async with generation_slots:
            answer = await generate_reply(session, history)
        await add_message(chat_id, user_id, "assistant", answer)
        await safe_send(bot, chat_id, answer)
    except OllamaError as exc:
        log.warning("Ollama error for user %s: %s", user_id, exc)
        await safe_send(bot, chat_id, f"⚠️ {exc}")
    except Exception:
        log.exception("Unexpected message handler error")
        await safe_send(bot, chat_id, "یک خطای پیش‌بینی‌نشده رخ داد. کمی بعد دوباره تلاش کن.")

async def main():
    if not BALE_TOKEN:
        raise SystemExit("BALE_TOKEN تنظیم نشده است. فایل .env را از روی .env.example بساز.")
    await initialize()
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT + 30)
    connector = aiohttp.TCPConnector(limit=30, ttl_dns_cache=300)
    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        bot = BaleClient(session)
        me = await bot.get_me()
        log.info("Connected to Bale bot: %s", me)
        try:
            await check_ollama(session)
            log.info("Ollama model is ready.")
        except OllamaError as exc:
            log.error("%s", exc)
            raise SystemExit(2)

        offset = None
        log.info("%s is running. Press Ctrl+C to stop.", BOT_NAME)
        while True:
            try:
                updates = await bot.get_updates(offset)
                for update in updates or []:
                    offset = update.get("update_id", 0) + 1
                    await handle_message(bot, session, update)
            except asyncio.CancelledError:
                raise
            except BaleAPIError as exc:
                log.error("Bale polling error: %s", exc)
                await asyncio.sleep(4)
            except Exception:
                log.exception("Polling loop error")
                await asyncio.sleep(3)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nربات متوقف شد.")
