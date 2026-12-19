from pathlib import Path
import os
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")

def env_int(name: str, default: int, minimum: int = 1, maximum: int = 100000) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError:
        value = default
    return max(minimum, min(value, maximum))

BALE_TOKEN = os.getenv("BALE_TOKEN", "").strip()
BALE_BASE_URL = os.getenv("BALE_BASE_URL", "https://tapi.bale.ai/bot").rstrip("/")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b").strip()
BOT_NAME = os.getenv("BOT_NAME", "آرش")
BOT_TAGLINE = os.getenv("BOT_TAGLINE", "هم‌صحبت هوشمند، دقیق و خوش‌فکر")
SYSTEM_PROMPT = os.getenv(
    "SYSTEM_PROMPT",
    "تو یک دستیار گفت‌وگومحور فارسی‌زبان، خوش‌برخورد، دقیق و طبیعی هستی. "
    "به زبان کاربر پاسخ بده. پاسخ‌ها را روشن، مفید و متناسب با درخواست تنظیم کن. "
    "اگر پاسخ را نمی‌دانی، صادقانه بگو و اطلاعات نساز. "
    "هرگز ادعا نکن انسان هستی یا تجربه شخصی واقعی داری. "
    "در صورت نیاز پاسخ را با تیتر و فهرست مرتب کن؛ بی‌جهت طولانی ننویس."
)
MAX_HISTORY = env_int("MAX_HISTORY", 16, 2, 60)
MAX_OUTPUT_TOKENS = env_int("MAX_OUTPUT_TOKENS", 1200, 128, 4096)
REQUEST_TIMEOUT = env_int("REQUEST_TIMEOUT", 240, 30, 900)
POLL_TIMEOUT = env_int("POLL_TIMEOUT", 25, 5, 50)
MAX_CONCURRENT_GENERATIONS = env_int("MAX_CONCURRENT_GENERATIONS", 1, 1, 8)
DATABASE_PATH = ROOT / os.getenv("DATABASE_PATH", "storage/chatbot.sqlite3")
