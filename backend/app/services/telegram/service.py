"""Telegram Bot API integration.

Phase 1: connection test + a generic send used by the test button.
Signal formatting and action buttons (TAKEN / SKIPPED / INVALIDATED /
MANUAL RESULT) arrive in Phase 6. Buttons only journal the user's decision —
they never trigger any order.
"""
import httpx

_API_BASE = "https://api.telegram.org"


class TelegramService:
    def __init__(self, bot_token: str, chat_id: str | None = None) -> None:
        self._token = bot_token
        self._chat_id = chat_id

    async def test_connection(self) -> tuple[bool, str]:
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.get(f"{_API_BASE}/bot{self._token}/getMe")
            if resp.status_code == 200 and resp.json().get("ok"):
                username = resp.json()["result"].get("username", "?")
                if self._chat_id:
                    ok, msg = await self.send_message("✅ Gold Futures Signal Platform — connection test.")
                    if not ok:
                        return False, f"Bot @{username} OK, but sending to chat failed: {msg}"
                    return True, f"Connected as @{username}. Test message sent."
                return True, f"Connected as @{username}. No chat_id configured yet."
            return False, f"HTTP {resp.status_code}: {resp.text[:200]}"
        except httpx.HTTPError as exc:
            return False, f"Connection error: {exc}"

    async def send_message(self, text: str) -> tuple[bool, str]:
        if not self._chat_id:
            return False, "TELEGRAM_CHAT_ID is not configured."
        try:
            async with httpx.AsyncClient(timeout=10) as client:
                resp = await client.post(
                    f"{_API_BASE}/bot{self._token}/sendMessage",
                    json={"chat_id": self._chat_id, "text": text},
                )
            if resp.status_code == 200 and resp.json().get("ok"):
                return True, "sent"
            return False, f"HTTP {resp.status_code}: {resp.text[:200]}"
        except httpx.HTTPError as exc:
            return False, f"Connection error: {exc}"
