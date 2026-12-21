import httpx
import pytest

from app.rag import ollama


def test_post_retourne_json(monkeypatch):
    def fake_post(_url, json, timeout):
        assert json == {"input": "bonjour"}
        assert timeout == 300
        return httpx.Response(
            200,
            json={"embeddings": [[1.0, 2.0]]},
            request=httpx.Request("POST", "http://ollama.test/api/embed"),
        )

    monkeypatch.setattr(ollama.httpx, "post", fake_post)

    assert ollama._post("/api/embed", {"input": "bonjour"}) == {"embeddings": [[1.0, 2.0]]}


def test_post_convertit_erreur_http_en_ollama_error(monkeypatch):
    def fake_post(_url, json, timeout):
        return httpx.Response(
            500,
            text="erreur interne",
            request=httpx.Request("POST", "http://ollama.test/api/embed"),
        )

    monkeypatch.setattr(ollama.httpx, "post", fake_post)

    with pytest.raises(ollama.OllamaError, match="Ollama injoignable ou en erreur"):
        ollama._post("/api/embed", {})


def test_post_convertit_connexion_refusee_en_ollama_error(monkeypatch):
    def fake_post(_url, json, timeout):
        raise httpx.ConnectError("connexion refusée")

    monkeypatch.setattr(ollama.httpx, "post", fake_post)

    with pytest.raises(ollama.OllamaError, match="Ollama injoignable ou en erreur"):
        ollama._post("/api/embed", {})
