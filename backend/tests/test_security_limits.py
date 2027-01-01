"""Garde-fous de sécurité : taille des requêtes, secret du scraper, erreurs non divulguées."""
from __future__ import annotations

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import ValidationError

from src.agent.schemas import (
    MAX_HISTORY_CHARS,
    MAX_HISTORY_MESSAGES,
    MAX_QUESTION_CHARS,
    ChatRequest,
)
from src.routes import chat, search, veille_scrape


@pytest.fixture
def client() -> TestClient:
    app = FastAPI()
    for module in (chat, search, veille_scrape):
        app.include_router(module.router)
    return TestClient(app)


def _msg(content: str, role: str = "user") -> dict[str, str]:
    return {"role": role, "content": content}


def test_question_at_limit_is_accepted():
    assert ChatRequest(question="a" * MAX_QUESTION_CHARS).question


def test_question_over_limit_is_rejected():
    with pytest.raises(ValidationError):
        ChatRequest(question="a" * (MAX_QUESTION_CHARS + 1))


def test_long_history_keeps_most_recent_messages_in_order():
    """Une longue conversation reste utilisable : on tronque, on ne rejette pas."""
    req = ChatRequest(question="préavis", history=[_msg(f"m{i}") for i in range(100)])
    assert len(req.history) == MAX_HISTORY_MESSAGES
    assert [h.content for h in req.history[-2:]] == ["m98", "m99"]


def test_history_is_bounded_in_characters():
    big = "x" * (MAX_HISTORY_CHARS // 2)
    req = ChatRequest(question="préavis", history=[_msg(big), _msg(big), _msg("dernier")])
    assert sum(len(h.content) for h in req.history) <= MAX_HISTORY_CHARS
    assert req.history[-1].content == "dernier"


def test_single_oversized_message_is_clipped():
    req = ChatRequest(question="préavis", history=[_msg("x" * (MAX_HISTORY_CHARS * 2))])
    assert len(req.history[0].content) == MAX_HISTORY_CHARS


def test_scrape_refuses_when_secret_is_not_configured(client, monkeypatch):
    monkeypatch.delenv("CRON_SECRET", raising=False)
    monkeypatch.setattr(veille_scrape, "_scrape_ohada", lambda c: pytest.fail("scraper lancé"))
    assert client.post("/api/veille/scrape").status_code == 503


@pytest.mark.parametrize("header", [None, "Bearer faux", "Bearer é".encode()])
def test_scrape_refuses_wrong_token(client, monkeypatch, header):
    monkeypatch.setenv("CRON_SECRET", "secret-de-test")
    monkeypatch.setattr(veille_scrape, "_scrape_ohada", lambda c: pytest.fail("scraper lancé"))
    headers = {"Authorization": header} if header else {}
    assert client.post("/api/veille/scrape", headers=headers).status_code == 401


def test_scrape_accepts_right_token(client, monkeypatch):
    monkeypatch.setenv("CRON_SECRET", "secret-de-test")
    monkeypatch.setattr(veille_scrape, "_scrape_ohada", lambda c: ([], []))
    monkeypatch.setattr(veille_scrape, "_scrape_jo_gabon", lambda c: ([], []))
    res = client.post("/api/veille/scrape", headers={"Authorization": "Bearer secret-de-test"})
    assert res.status_code == 200


def _boom(*args, **kwargs):
    raise RuntimeError("postgres://utilisateur:motdepasse@interne")


def test_chat_error_does_not_leak_internal_details(client, monkeypatch):
    monkeypatch.setattr(chat.get_settings(), "anthropic_api_key", "cle-de-test", raising=False)
    monkeypatch.setattr(chat, "run_chat", _boom)
    res = client.post("/api/chat", json={"question": "durée du préavis"})
    assert res.status_code == 502
    assert "interne" not in res.text


def test_search_error_does_not_leak_internal_details(client, monkeypatch):
    monkeypatch.setattr(search.retriever, "search", _boom)
    res = client.post("/api/search-semantic", json={"q": "préavis"})
    assert res.status_code == 502
    assert "interne" not in res.text
