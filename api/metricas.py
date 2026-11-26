"""Métricas locales de latencia para la demo de voz.

Son métricas en memoria del proceso, adecuadas para el laboratorio, no un
sistema de observabilidad distribuido ni persistente.
"""
from collections import deque
from threading import Lock

_MAX_MUESTRAS = 1000
_lock = Lock()
_ttft_ms: deque[float] = deque(maxlen=_MAX_MUESTRAS)
_duracion_ms: deque[float] = deque(maxlen=_MAX_MUESTRAS)


def registrar_turno(ttft_ms: float, duracion_ms: float) -> None:
    with _lock:
        _ttft_ms.append(round(ttft_ms, 2))
        _duracion_ms.append(round(duracion_ms, 2))


def _percentil(valores: list[float], percentil: float) -> float | None:
    if not valores:
        return None
    ordenados = sorted(valores)
    indice = max(0, min(len(ordenados) - 1, int((percentil / 100) * len(ordenados) + 0.999999) - 1))
    return round(ordenados[indice], 2)


def resumen_metricas() -> dict:
    with _lock:
        ttft = list(_ttft_ms)
        duracion = list(_duracion_ms)
    return {
        "muestras": len(ttft),
        "unidad": "ms",
        "ttft": {"p50": _percentil(ttft, 50), "p95": _percentil(ttft, 95)},
        "duracion_turno": {"p50": _percentil(duracion, 50), "p95": _percentil(duracion, 95)},
        "nota": "Métricas en memoria del proceso; se reinician al reiniciar el servicio.",
    }


def limpiar_metricas() -> None:
    with _lock:
        _ttft_ms.clear()
        _duracion_ms.clear()
