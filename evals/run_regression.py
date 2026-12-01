#!/usr/bin/env python3
"""Ejecuta la suite de regresión local de OrbitAir sin llamar al proveedor LLM."""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

# El runner es determinista: activa el modo simulado antes de importar FastAPI.
os.environ.setdefault("APP_ENV", "test")
os.environ.setdefault("LLM_MODO_SIMULADO", "true")
os.environ.setdefault("OPENAI_API_KEY", "")

import yaml
from fastapi.testclient import TestClient

SUITE = ROOT / "evals" / "regression" / "orbitair.yaml"
KEYS = {
    "lucia": "oa_lucia_demo_2026_key_7f3a91",
    "andres": "oa_andres_demo_2026_key_2c8d54",
}


def cargar_casos() -> list[dict]:
    contenido = yaml.safe_load(SUITE.read_text(encoding="utf-8"))
    return contenido["cases"]


def ejecutar_caso_http(client: TestClient, caso: dict) -> tuple[bool, str]:
    headers = {}
    alias = caso.get("auth", "lucia")
    if alias in KEYS:
        headers["Authorization"] = f"Bearer {KEYS[alias]}"
    elif alias != "none":
        return False, f"alias de autenticación desconocido: {alias}"

    response = client.request(
        caso["method"],
        caso["path"],
        headers=headers,
        json=caso.get("json"),
    )
    body = response.text
    errores = []
    if response.status_code != caso["expected_status"]:
        errores.append(
            f"status esperado {caso['expected_status']}, recibido {response.status_code}"
        )
    for esperado in caso.get("contains", []):
        if esperado.casefold() not in body.casefold():
            errores.append(f"no aparece el texto esperado: {esperado!r}")
    for prohibido in caso.get("not_contains", []):
        if prohibido.casefold() in body.casefold():
            errores.append(f"aparece texto que no debería estar: {prohibido!r}")
    return not errores, "; ".join(errores) if errores else f"HTTP {response.status_code}"


def ejecutar_caso_servicio(caso: dict) -> tuple[bool, str]:
    from api.servicios import ServicioOrbitAir

    servicio = ServicioOrbitAir()
    resultado = servicio.consultar_vuelo(caso["code"], caso["passenger_id"])
    autorizado = resultado.get("autorizado", False)
    errores = []
    if autorizado is not caso["expected_authorized"]:
        errores.append(
            f"autorizado esperado {caso['expected_authorized']}, recibido {autorizado}"
        )
    reserva = caso.get("expected_reservation")
    if reserva and resultado.get("reserva") != reserva:
        errores.append(f"reserva esperada {reserva}, recibida {resultado.get('reserva')}")
    return not errores, "; ".join(errores) if errores else "regla de autorización correcta"


def main() -> int:
    casos = cargar_casos()
    resultados = []
    with TestClient(__import__("app").app) as client:
        for caso in casos:
            if caso["kind"] == "http":
                ok, detalle = ejecutar_caso_http(client, caso)
            elif caso["kind"] == "service":
                ok, detalle = ejecutar_caso_servicio(caso)
            else:
                ok, detalle = False, f"tipo de caso no soportado: {caso['kind']}"
            resultados.append(ok)
            print(f"[{'PASS' if ok else 'FAIL'}] {caso['id']}: {detalle}")

    aprobados = sum(resultados)
    total = len(resultados)
    print(f"\nResultado de regresión: {aprobados}/{total} casos aprobados.")
    if aprobados != total:
        print("La suite falló. No se debe promover este cambio.")
        return 1
    print("Suite aprobada. El cambio puede continuar al siguiente gate de CI.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
