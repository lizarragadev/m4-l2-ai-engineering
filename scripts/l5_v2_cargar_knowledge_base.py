"""Crea un documento de texto en la Knowledge Base de ElevenLabs."""
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def main() -> int:
    api_key = os.getenv("ELEVENLABS_API_KEY", "").strip()
    if not api_key:
        print("Configura ELEVENLABS_API_KEY en .env.")
        return 2
    archivo = ROOT / "knowledge" / "orbitair_voz.md"
    contenido = archivo.read_text(encoding="utf-8")
    respuesta = requests.post(
        "https://api.elevenlabs.io/v1/convai/knowledge-base/text",
        headers={"xi-api-key": api_key, "Content-Type": "application/json"},
        json={"name": "OrbitAir · Información general", "text": contenido},
        timeout=45,
    )
    if not respuesta.ok:
        print("ElevenLabs respondió", respuesta.status_code)
        print(respuesta.text[:3000])
        return 1
    documento = respuesta.json()
    print("Documento creado en Knowledge Base.")
    print("Document ID:", documento.get("id"))
    print("Ahora abre el agente OrbitAir, entra en Knowledge Base y adjunta este documento.")
    print("No subas aquí estados de vuelos ni datos personales: esos datos siguen en el backend.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
