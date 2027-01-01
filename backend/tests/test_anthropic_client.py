"""Le vrai SDK Anthropic accepte-t-il les appels que nous faisons ?

Les autres tests remplacent nos fonctions : ils n'ont pas vu qu'une version plus
récente du SDK refusait `temperature`, ce qui a rendu Ama'IA muette en production.
Ici, seul le réseau est simulé.
"""
from __future__ import annotations

import functools
import json

import anthropic
import httpx
import pytest

from src.agent import llm
from src.config import get_settings
from src.rag import query_rewriter


@pytest.fixture
def sent(monkeypatch):
    """Corps des requêtes qui atteignent réellement la couche HTTP."""
    bodies: list[dict] = []

    def handler(request: httpx.Request) -> httpx.Response:
        body = json.loads(request.content)
        bodies.append(body)
        return httpx.Response(200, json={
            "id": "msg_test", "type": "message", "role": "assistant", "model": body["model"],
            "content": [{"type": "text", "text": "Variante un\nVariante deux"}],
            "stop_reason": "end_turn", "stop_sequence": None,
            "usage": {"input_tokens": 1, "output_tokens": 1},
        })

    client = httpx.Client(transport=httpx.MockTransport(handler))
    monkeypatch.setattr(
        anthropic, "Anthropic", functools.partial(anthropic.Anthropic, http_client=client)
    )
    monkeypatch.setenv("ANTHROPIC_API_KEY", "test")
    get_settings.cache_clear()
    query_rewriter._rewrite_cached.cache_clear()
    yield bodies
    get_settings.cache_clear()
    query_rewriter._rewrite_cached.cache_clear()


def test_chat_call_reaches_the_api(sent):
    msg = llm.create_text_only(system="s", messages=[{"role": "user", "content": "q"}])
    assert llm.extract_text_blocks(msg.content) == "Variante un\nVariante deux"
    assert len(sent) == 1, "le modèle principal doit suffire, sans repli"
    assert sent[0]["model"] == get_settings().anthropic_model
    assert sent[0]["temperature"] == 0.2


def test_query_rewriter_call_reaches_the_api(sent):
    assert query_rewriter.rewrite("Quel préavis ?") == ["Variante un", "Variante deux"]
    assert sent[0]["temperature"] == 0
