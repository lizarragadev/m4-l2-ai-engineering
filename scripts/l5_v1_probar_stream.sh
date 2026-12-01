#!/usr/bin/env bash
set -euo pipefail
: "${ORBITAIR_BASE_URL:?Configura ORBITAIR_BASE_URL}"
: "${ORBITAIR_API_KEY:?Configura ORBITAIR_API_KEY}"
BASE="${ORBITAIR_BASE_URL%/}"

curl -N --fail-with-body -X POST "$BASE/v1/chat/completions" \
  -H "Authorization: Bearer ${ORBITAIR_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{"model":"gpt-4.1-mini","stream":true,"messages":[{"role":"user","content":"¿Cómo viene mi vuelo OA1203?"}]}'
