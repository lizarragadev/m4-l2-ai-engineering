#!/usr/bin/env bash
set -euo pipefail
: "${ORBITAIR_BASE_URL:?Configura ORBITAIR_BASE_URL}"
: "${ORBITAIR_API_KEY:?Configura ORBITAIR_API_KEY con la key demo de Lucía}"
BASE="${ORBITAIR_BASE_URL%/}"
AUTH="Authorization: Bearer ${ORBITAIR_API_KEY}"

printf '\n=== Consulta general: streaming ===\n'
curl -N --fail-with-body -X POST "$BASE/v1/chat/completions" \
  -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"model":"gpt-4.1-mini","stream":true,"messages":[{"role":"user","content":"¿Qué consultas puedo hacer con OrbitAir?"}]}'

printf '\n=== Consulta de vuelo: streaming con herramienta ===\n'
curl -N --fail-with-body -X POST "$BASE/v1/chat/completions" \
  -H "$AUTH" -H 'Content-Type: application/json' \
  -d '{"model":"gpt-4.1-mini","stream":true,"messages":[{"role":"user","content":"¿Cómo viene mi vuelo OA1203?"}]}'

printf '\n=== Métricas acumuladas del proceso ===\n'
curl --fail-with-body -sS "$BASE/metrics" -H "$AUTH"
printf '\n'
