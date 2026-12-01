#!/usr/bin/env python3
"""Genera un reporte de observabilidad con Langfuse y las métricas de OrbitAir."""
from __future__ import annotations

import argparse
import os
import statistics
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import httpx
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")


def percentil(valores: list[float], p: float) -> float | None:
    if not valores:
        return None
    ordenados = sorted(valores)
    indice = max(0, min(len(ordenados) - 1, int((p / 100) * len(ordenados) + 0.999999) - 1))
    return round(ordenados[indice], 2)


def latencia_ms(observacion: dict) -> float | None:
    inicio = observacion.get("startTime")
    fin = observacion.get("endTime")
    if not inicio or not fin:
        return None
    try:
        t0 = datetime.fromisoformat(inicio.replace("Z", "+00:00"))
        t1 = datetime.fromisoformat(fin.replace("Z", "+00:00"))
        return max(0.0, (t1 - t0).total_seconds() * 1000)
    except (TypeError, ValueError):
        return None


def consultar_langfuse(horas: int) -> list[dict]:
    public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "").strip()
    secret_key = os.getenv("LANGFUSE_SECRET_KEY", "").strip()
    if not public_key or not secret_key:
        raise RuntimeError("Configura LANGFUSE_PUBLIC_KEY y LANGFUSE_SECRET_KEY.")

    base_url = os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com").rstrip("/")
    ahora = datetime.now(timezone.utc)
    params = {
        "fromStartTime": (ahora - timedelta(hours=horas)).isoformat(),
        "toStartTime": ahora.isoformat(),
        "fields": "core,basic,time,trace_context",
        "name": "orbitair.chat.completions",
        "limit": 1000,
    }
    observaciones = []
    cursor = None
    with httpx.Client(
        base_url=base_url,
        auth=(public_key, secret_key),
        timeout=60.0,
    ) as client:
        # La API usa cursor; una página puede estar vacía y aun así tener cursor.
        for _ in range(10):
            consulta = dict(params)
            if cursor:
                consulta["cursor"] = cursor
            response = client.get("/api/public/v2/observations", params=consulta)
            response.raise_for_status()
            payload = response.json()
            observaciones.extend(payload.get("data", []))
            cursor = (payload.get("meta") or {}).get("cursor")
            if not cursor:
                break
    return observaciones


def consultar_metricas_orbitair() -> dict | None:
    base_url = os.getenv("ORBITAIR_BASE_URL", "").rstrip("/")
    api_key = os.getenv("ORBITAIR_API_KEY", "").strip()
    if not base_url or not api_key:
        return None
    response = httpx.get(
        f"{base_url}/metrics",
        headers={"Authorization": f"Bearer {api_key}"},
        timeout=30.0,
    )
    response.raise_for_status()
    return response.json()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hours", type=int, default=24, help="Ventana de observación (1 a 168 horas).")
    args = parser.parse_args()
    if not 1 <= args.hours <= 168:
        parser.error("--hours debe estar entre 1 y 168.")

    try:
        observaciones = consultar_langfuse(args.hours)
        latencias = [
            valor for item in observaciones
            if (valor := latencia_ms(item)) is not None
        ]
        errores = [
            item for item in observaciones
            if str(item.get("level", "")).upper() == "ERROR"
        ]
        advertencias = [
            item for item in observaciones
            if str(item.get("level", "")).upper() == "WARNING"
        ]

        print(f"=== Langfuse · últimas {args.hours} horas ===")
        print(f"Trazas/observaciones de OrbitAir: {len(observaciones)}")
        print(f"Errores: {len(errores)}")
        print(f"Advertencias: {len(advertencias)}")
        if latencias:
            print(f"Latencia p50: {percentil(latencias, 50)} ms")
            print(f"Latencia p95: {percentil(latencias, 95)} ms")
            print(f"Latencia promedio: {round(statistics.mean(latencias), 2)} ms")
        else:
            print("Aún no hay observaciones con duración disponible en ese intervalo.")

        metricas = consultar_metricas_orbitair()
        print("\n=== Métricas locales del proceso OrbitAir ===")
        if metricas is None:
            print("No se consultaron: define ORBITAIR_BASE_URL y ORBITAIR_API_KEY.")
        else:
            print(f"Muestras en memoria: {metricas.get('muestras', 0)}")
            print(f"TTFT p50/p95: {metricas.get('ttft', {}).get('p50')} / {metricas.get('ttft', {}).get('p95')} ms")
            print(
                "Duración p50/p95: "
                f"{metricas.get('duracion_turno', {}).get('p50')} / "
                f"{metricas.get('duracion_turno', {}).get('p95')} ms"
            )
            print(metricas.get("nota", ""))

        if not observaciones:
            print(
                "\nConsejo: realiza primero una conversación de prueba con el agente. "
                "La lectura de Langfuse puede tardar unos segundos en estar disponible."
            )
        return 0
    except (RuntimeError, httpx.HTTPError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
