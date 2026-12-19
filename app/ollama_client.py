import aiohttp
from .config import OLLAMA_URL, OLLAMA_MODEL, SYSTEM_PROMPT, MAX_OUTPUT_TOKENS, REQUEST_TIMEOUT

class OllamaError(RuntimeError):
    pass

async def check_ollama(session):
    try:
        async with session.get(f"{OLLAMA_URL}/api/tags",
                               timeout=aiohttp.ClientTimeout(total=12)) as response:
            response.raise_for_status()
            payload = await response.json()
    except Exception as exc:
        raise OllamaError(
            "به سرویس Ollama وصل نشدم. مطمئن شو برنامه Ollama باز است و آدرس آن درست تنظیم شده."
        ) from exc
    names = {m.get("name", "") for m in payload.get("models", [])}
    if OLLAMA_MODEL not in names and not any(
        name.split(":")[0] == OLLAMA_MODEL.split(":")[0] for name in names
    ):
        available = ", ".join(sorted(names)) or "هیچ مدلی پیدا نشد"
        raise OllamaError(
            f"مدل «{OLLAMA_MODEL}» در Ollama پیدا نشد. مدل‌های موجود: {available}. "
            f"در CMD دستور ollama pull {OLLAMA_MODEL} را اجرا کن."
        )

async def generate_reply(session, history):
    messages = [{"role": "system", "content": SYSTEM_PROMPT}, *history]
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": False,
        "think": False,
        "options": {
            "temperature": 0.75,
            "top_p": 0.9,
            "num_ctx": 8192,
            "num_predict": MAX_OUTPUT_TOKENS
        }
    }
    try:
        async with session.post(f"{OLLAMA_URL}/api/chat", json=payload, timeout=timeout) as response:
            data = await response.json(content_type=None)
            if response.status >= 400:
                raise OllamaError(data.get("error", f"Ollama HTTP {response.status}"))
    except OllamaError:
        raise
    except Exception as exc:
        raise OllamaError("در ارتباط با مدل محلی مشکلی پیش آمد؛ Ollama را بررسی کن.") from exc

    answer = (data.get("message") or {}).get("content", "").strip()
    # Defensive cleanup in case a model/template emits reasoning markers.
    if "<think>" in answer and "</think>" in answer:
        answer = answer.split("</think>", 1)[-1].strip()
    if not answer:
        raise OllamaError("مدل این بار پاسخ متنی تولید نکرد. دوباره تلاش کن.")
    return answer
