"""Exercise the real route, narrative helpers and PDF renderer without network calls."""

from io import BytesIO
from unittest.mock import AsyncMock, Mock

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from app import main

ADDRESS = "100 Main Street, Seattle, WA"


@pytest.fixture
def report(monkeypatch, httpx_mock):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    httpx_mock.add_response(json=[{"display_name": ADDRESS, "lat": "47.60", "lon": "-122.33"}])
    httpx_mock.add_response(json={"features": [{"attributes": {
        "PRIMARY_NAME": "Sample & Sons", "LATITUDE83": 47.601, "LONGITUDE83": -122.33,
    }}]})

    def fetch_text():
        with TestClient(main.app) as client:
            response = client.post("/generate-report", json={"address": ADDRESS, "radiusMiles": 2})
        assert response.status_code == 200
        assert response.headers["content-type"] == "application/pdf"
        assert response.content.startswith(b"%PDF-")
        pdf = PdfReader(BytesIO(response.content))
        text = " ".join(" ".join(page.extract_text() for page in pdf.pages).split())
        assert ADDRESS in text
        assert "Sample & Sons" in text
        return text

    return fetch_text


def test_report_without_key(report, monkeypatch):
    factory = Mock()
    monkeypatch.setattr(main, "AsyncOpenAI", factory)
    text = report()
    factory.assert_not_called()
    assert "1 facility record within 2 miles" in text
    assert "Miami" not in text


@pytest.fixture
def completions(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    client = AsyncMock()
    monkeypatch.setattr(main, "AsyncOpenAI", Mock(return_value=client))
    return client.chat.completions.create


def completion(text):
    choice = Mock()
    choice.message.content = text
    return Mock(choices=[choice])


def test_report_uses_both_generated_sections(report, completions):
    completions.side_effect = [completion("Generated description."), completion("Generated findings.")]
    text = report()
    assert completions.await_count == 2
    assert "Generated description." in text
    assert "Generated findings." in text


def test_report_falls_back_if_one_section_fails(report, completions, caplog):
    completions.side_effect = [completion("Partial description."), RuntimeError("provider unavailable")]
    text = report()
    assert "Partial description." not in text
    assert "47.60000" in text
    assert "1 facility record within 2 miles" in text
    assert "Using template text" in caplog.text
