import logging
import os
import httpx
import pytest
from fastapi.testclient import TestClient
from openai import RateLimitError

# El workflow configura LLM_MODO_SIMULADO=true antes de importar app.
from app import app

KEY = "oa_lucia_demo_2026_key_7f3a91"


def test_health_and_ready():
    with TestClient(app) as client:
        assert client.get("/health").status_code == 200
        assert client.get("/ready").status_code == 200


def test_auth_required():
    with TestClient(app) as client:
        response = client.post("/v1/consultas", json={"mensaje": "¿Cómo viene OA1203?"})
        assert response.status_code == 401
        assert response.headers.get("www-authenticate") == "Bearer"


def test_consulta_end_to_end_mock():
    with TestClient(app) as client:
        response = client.post("/v1/consultas", headers={"Authorization": f"Bearer {KEY}"},
                               json={"mensaje": "¿Cómo viene el vuelo OA1203?"})
        assert response.status_code == 200
        assert response.json()["derivado"] is True
        assert "OA1203" in response.json()["respuesta"]


def test_chat_completions_sse_for_elevenlabs():
    with TestClient(app) as client:
        response = client.post(
            "/v1/chat/completions",
            headers={"Authorization": f"Bearer {KEY}"},
            json={"model": "gpt-4.1-mini", "stream": True,
                  "messages": [{"role": "user", "content": "¿Cómo viene el vuelo OA1203?"}]},
        )
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/event-stream")
        assert '"object": "chat.completion.chunk"' in response.text
        assert "OA1203" in response.text
        assert "data: [DONE]" in response.text


def test_metrics_endpoint_requires_auth_and_returns_percentiles():
    with TestClient(app) as client:
        denied = client.get("/metrics")
        assert denied.status_code == 401
        response = client.get("/metrics", headers={"Authorization": f"Bearer {KEY}"})
        assert response.status_code == 200
        datos = response.json()
        assert datos["unidad"] == "ms"
        assert "p50" in datos["ttft"]
        assert "p95" in datos["duracion_turno"]


def test_equipaje_autorizado_para_lucia():
    with TestClient(app) as client:
        response = client.post(
            "/v1/chat/completions",
            headers={"Authorization": f"Bearer {KEY}"},
            json={"stream": True,
                  "messages": [{"role": "user", "content": "¿Dónde está mi valija OA-582331?"}]},
        )
        assert response.status_code == 200
        assert "OA-582331" in response.text
        assert "tránsito." in response.text


def test_equipaje_no_se_comparte_entre_pasajeros():
    with TestClient(app) as client:
        response = client.post(
            "/v1/chat/completions",
            headers={"Authorization": "Bearer oa_andres_demo_2026_key_2c8d54"},
            json={"stream": True,
                  "messages": [{"role": "user", "content": "¿Dónde está la valija OA-582331?"}]},
        )
        assert response.status_code == 200
        assert "autorización" in response.text


def test_chat_completions_rejects_non_streaming_mode():
    with TestClient(app) as client:
        response = client.post(
            "/v1/chat/completions",
            headers={"Authorization": f"Bearer {KEY}"},
            json={"stream": False, "messages": [{"role": "user", "content": "Hola, OrbitAir"}]},
        )
        assert response.status_code == 400
        assert response.json()["error"]["codigo"] == "STREAM_REQUERIDO"


@pytest.mark.parametrize(
    "error_body",
    [
        {
            "error": {
                "code": "insufficient_quota",
                "type": "insufficient_quota",
                "message": "detalle privado de prueba",
            }
        },
        {
            "code": "insufficient_quota",
            "type": "insufficient_quota",
            "message": "detalle privado de prueba",
        },
    ],
)
def test_chat_completions_logs_provider_error_without_response_body(
    monkeypatch, caplog, error_body
):
    def fallar(*args, **kwargs):
        request = httpx.Request("POST", "https://api.openai.com/v1/chat/completions")
        response = httpx.Response(429, request=request)
        raise RateLimitError(
            "detalle privado de prueba",
            response=response,
            body=error_body,
        )

    monkeypatch.setattr("api.voz.generar_chunks", fallar)
    caplog.set_level(logging.ERROR, logger="orbitair")

    with TestClient(app) as client:
        response = client.post(
            "/v1/chat/completions",
            headers={"Authorization": f"Bearer {KEY}"},
            json={"stream": True, "messages": [{"role": "user", "content": "Hola"}]},
        )

    assert response.status_code == 200
    assert "RateLimitError" in caplog.text
    assert "429" in caplog.text
    assert "insufficient_quota" in caplog.text
    assert "detalle privado de prueba" not in caplog.text


def test_chat_completions_ends_langfuse_span_without_context_manager(monkeypatch):
    class Span:
        def __init__(self):
            self.updated = False
            self.ended = False

        def update(self, **kwargs):
            self.updated = True

        def end(self):
            self.ended = True

    class Client:
        def __init__(self):
            self.span = Span()

        def start_observation(self, **kwargs):
            return self.span

    langfuse_client = Client()
    monkeypatch.setattr("langfuse.get_client", lambda: langfuse_client)
    monkeypatch.setenv("LANGFUSE_PUBLIC_KEY", "test-public-key")
    monkeypatch.setenv("LANGFUSE_SECRET_KEY", "test-secret-key")

    with TestClient(app) as client:
        response = client.post(
            "/v1/chat/completions",
            headers={"Authorization": f"Bearer {KEY}"},
            json={"stream": True, "messages": [{"role": "user", "content": "Hola"}]},
        )

    assert response.status_code == 200
    assert langfuse_client.span.updated
    assert langfuse_client.span.ended
