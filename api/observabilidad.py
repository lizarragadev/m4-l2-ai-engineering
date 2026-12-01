"""Instrumentación opcional de OrbitAir con Langfuse.

No registra el texto de las conversaciones ni datos de reservas. Si Langfuse no
está configurado o no está disponible, la API continúa funcionando normalmente.
"""
from __future__ import annotations

import logging
import os

logger = logging.getLogger("orbitair.observability")


def trazar_turno(cantidad_mensajes: int):
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "").strip()
    secret_key = os.getenv("LANGFUSE_SECRET_KEY", "").strip()
    if not public_key or not secret_key:
        return None

    try:
        from langfuse import get_client

        cliente = get_client()
        return cliente.start_observation(
            as_type="span",
            name="orbitair.chat.completions",
            input={"message_count": cantidad_mensajes},
            metadata={
                "service": "orbitair-api",
                "channel": "elevenlabs-custom-llm",
            },
        )
    except Exception as exc:
        # Observabilidad nunca debe tumbar una consulta del pasajero.
        logger.warning("No se pudo iniciar una traza de Langfuse: %s", type(exc).__name__)
        return None



def actualizar_traza(traza, **campos) -> None:
    """Actualiza y cierra una observación sin afectar la respuesta principal."""
    if traza is None:
        return
    try:
        traza.update(**campos)
    except Exception as exc:
        logger.warning("No se pudo actualizar una traza de Langfuse: %s", type(exc).__name__)
    finally:
        try:
            traza.end()
        except Exception as exc:
            logger.warning("No se pudo cerrar una traza de Langfuse: %s", type(exc).__name__)
