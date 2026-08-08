from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.ai.openrouter_provider import OpenRouterProvider


@pytest.mark.asyncio
async def test_openrouter_rejects_401():
    provider = OpenRouterProvider("sk-or-bad")
    mock_resp = MagicMock(status_code=401, text="unauthorized")

    with patch("app.services.ai.openrouter_provider.httpx.AsyncClient") as client_cls:
        client = AsyncMock()
        client.get.return_value = mock_resp
        client.__aenter__.return_value = client
        client.__aexit__.return_value = None
        client_cls.return_value = client
        ok, msg = await provider.test_connection("openai/o3")

    assert ok is False
    assert "Invalid" in msg


@pytest.mark.asyncio
async def test_openrouter_reports_model_available():
    provider = OpenRouterProvider("sk-or-good")
    mock_resp = MagicMock(status_code=200)
    mock_resp.json.return_value = {"data": [{"id": "openai/o3"}, {"id": "anthropic/claude-sonnet-4"}]}

    with patch("app.services.ai.openrouter_provider.httpx.AsyncClient") as client_cls:
        client = AsyncMock()
        client.get.return_value = mock_resp
        client.__aenter__.return_value = client
        client.__aexit__.return_value = None
        client_cls.return_value = client
        ok, msg = await provider.test_connection("openai/o3")

    assert ok is True
    assert "available" in msg
