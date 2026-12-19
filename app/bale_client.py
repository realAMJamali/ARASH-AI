import aiohttp
from .config import BALE_BASE_URL, BALE_TOKEN, POLL_TIMEOUT

class BaleAPIError(RuntimeError):
    pass

class BaleClient:
    def __init__(self, session):
        self.session = session
        self.api = f"{BALE_BASE_URL}{BALE_TOKEN}/"

    async def call(self, method, payload=None, params=None, timeout=None, http_method="POST"):
        url = self.api + method
        request_timeout = timeout or aiohttp.ClientTimeout(total=40)
        try:
            if http_method.upper() == "GET":
                request = self.session.get(url, params=params or payload, timeout=request_timeout)
            else:
                request = self.session.post(url, json=payload, params=params, timeout=request_timeout)
            async with request as response:
                data = await response.json(content_type=None)
                if response.status >= 400 or not data.get("ok", False):
                    raise BaleAPIError(data.get("description", f"Bale HTTP {response.status}"))
                return data.get("result")
        except BaleAPIError:
            raise
        except Exception as exc:
            raise BaleAPIError(f"ارتباط با بله ناموفق بود: {exc}") from exc

    async def get_me(self):
        return await self.call("getMe", http_method="GET")

    async def get_updates(self, offset):
        params = {"timeout": POLL_TIMEOUT}
        if offset is not None:
            params["offset"] = offset
        return await self.call(
            "getUpdates", params=params,
            timeout=aiohttp.ClientTimeout(total=POL_TIMEOUT_SECONDS()),
            http_method="GET"
        )

    async def send_message(self, chat_id, text, reply_markup=None):
        payload = {"chat_id": chat_id, "text": text}
        if reply_markup:
            payload["reply_markup"] = reply_markup
        return await self.call("sendMessage", payload=payload)

def POL_TIMEOUT_SECONDS():
    return POLL_TIMEOUT + 15
