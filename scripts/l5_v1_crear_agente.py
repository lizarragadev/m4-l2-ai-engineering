"""Crea o actualiza el agente OrbitAir en ElevenLabs usando Custom LLM."""
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def main() -> int:
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    secret_id = os.getenv("ELEVENLABS_SECRET_ID", "").strip()
    orbitair_key = (os.getenv("ORBITAIR_API_KEY") or os.getenv("DEMO_API_KEY_WEB_LUCIA", "")).strip()
    base_url = os.getenv("ORBITAIR_BASE_URL", "").strip().rstrip("/")
    model_id = os.getenv("ELEVENLABS_CUSTOM_MODEL_ID", "gpt-4.1-mini").strip()
    agent_id = os.getenv("ELEVENLABS_AGENT_ID", "").strip()

    faltantes = [nombre for nombre, valor in {
        "ELEVENLABS_API_KEY": api_key,
        "ORBITAIR_API_KEY o DEMO_API_KEY_WEB_LUCIA": orbitair_key,
        "ORBITAIR_BASE_URL": base_url,
    }.items() if not valor]
    if faltantes:
        print("Faltan variables: " + ", ".join(faltantes))
        return 2

    if not base_url.startswith("https://"):
        print("ORBITAIR_BASE_URL debe ser una URL HTTPS pública de Railway.")
        return 2

    if not secret_id:
        print("Creando secreto ORBITAIR_API_KEY en ElevenLabs...")
        secreto = requests.post(
            "https://api.elevenlabs.io/v1/convai/secrets",
            headers={"xi-api-key": api_key, "Content-Type": "application/json"},
            json={"type": "new", "name": "ORBITAIR_API_KEY", "value": orbitair_key},
            timeout=30,
        )
        if not secreto.ok:
            print("No se pudo crear el secreto:", secreto.status_code)
            print(secreto.text[:2000])
            return 1
        secret_id = secreto.json()["secret_id"]
        print("Secreto creado y almacenado de forma segura.")

    config = {
        "name": "OrbitAir · Agente de voz",
        "tags": ["orbitair", "henry-projects", "m4-l5"],
        "platform_settings": {
            "guardrails": {
                "version": "1",
                "focus": {"is_enabled": True},
                "prompt_injection": {"is_enabled": True},
            },
        },
        "conversation_config": {
            "agent": {
                "language": "es",
                "first_message": "Hola, soy el asistente virtual de OrbitAir. ¿En qué puedo ayudarte?",
                "prompt": {
                    "prompt": (
                        "Eres el canal de voz de OrbitAir. Habla en español, con frases breves y naturales. "
                        "Pide el código del vuelo cuando sea necesario. No inventes estados, horarios ni reservas. "
                        "El backend valida la identidad y consulta los datos. No pidas tarjetas, claves ni códigos de seguridad."
                    ),
                    "llm": "custom-llm",
                    "custom_llm": {
                        "url": f"{base_url}/v1/chat/completions",
                        "model_id": model_id,
                        "api_key": {"secret_id": secret_id},
                        "api_type": "chat_completions",
                    },
                },
            },
        },
    }

    endpoint = (f"https://api.elevenlabs.io/v1/convai/agents/{agent_id}"
                if agent_id else "https://api.elevenlabs.io/v1/convai/agents/create")
    metodo = requests.patch if agent_id else requests.post
    print("Operación:", "actualizar agente existente" if agent_id else "crear agente nuevo")
    print("Endpoint LLM:", config["conversation_config"]["agent"]["prompt"]["custom_llm"]["url"])
    respuesta = metodo(endpoint, headers={"xi-api-key": api_key, "Content-Type": "application/json"},
                       json=config, timeout=45)
    if not respuesta.ok:
        print("ElevenLabs respondió", respuesta.status_code)
        print(respuesta.text[:3000])
        return 1
    resultado = respuesta.json()
    nuevo_id = resultado.get("agent_id") or agent_id
    print("Agente configurado correctamente.")
    print("Secret ID asociado:", secret_id)
    print("ELEVENLABS_AGENT_ID=" + str(nuevo_id))
    print("Siguiente paso: abre el agente, selecciona una voz española y publica los cambios.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
