import logging

import pytest

from app import gemini_service
from app.gemini_service import GeminiUnavailableError


class FailingModels:
    def generate_content(self, **kwargs):
        raise RuntimeError("provider rejected request: invalid model")


class FakeClient:
    def __init__(self, api_key):
        self.models = FailingModels()


def test_classify_message_logs_provider_error_without_api_key(monkeypatch, caplog):
    api_key = "test-api-key"
    monkeypatch.setenv("GEMINI_API_KEY", api_key)
    monkeypatch.setattr(gemini_service.genai, "Client", FakeClient)

    with caplog.at_level(logging.ERROR, logger="app.gemini_service"):
        with pytest.raises(GeminiUnavailableError):
            gemini_service.classify_message("A customer message")

    assert "provider rejected request: invalid model" in caplog.text
    assert api_key not in caplog.text
