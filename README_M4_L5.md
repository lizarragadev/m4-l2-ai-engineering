# M4 · L5 Voz con ElevenLabs Agents

Extensión del servicio OrbitAir de M4 L1/L2 para conectarlo a ElevenLabs Agents mediante Custom LLM. No se reemplaza FastAPI ni se crea otro backend.

Este README reúne los pasos técnicos de preparación. El parlamento completo, listo para leer durante la grabación, está en [GUIONES_M4_L5_VOICE_AGENTS.md](./GUIONES_M4_L5_VOICE_AGENTS.md); allí las indicaciones de pantalla están separadas del texto hablado.

## Qué agrega esta versión

- `POST /v1/chat/completions`: endpoint compatible con Chat Completions y Server-Sent Events (SSE), con autenticación Bearer.
- `GET /metrics`: métricas JSON de TTFT y duración de turno (p50/p95), protegidas con la misma API key.
- Consulta de equipaje `OA-582331`, autorizada únicamente para la pasajera `P-1001` (Lucía).
- `knowledge/orbitair_voz.md`: base de conocimiento estática de ejemplo.
- `scripts/l5_v1_crear_agente.py`: crea o actualiza un agente y crea un secreto de workspace para la API key de OrbitAir.
- `scripts/l5_v2_cargar_knowledge_base.py`: crea el documento en la Knowledge Base de ElevenLabs.
- Scripts para probar streaming y métricas.

## Requisitos

- Python 3.12 y dependencias del proyecto.
- Servicio OrbitAir desplegado en Railway con URL HTTPS.
- OpenAI API key configurada en Railway (`OPENAI_API_KEY`).
- Cuenta ElevenLabs con acceso a Agents y una API key con permisos de agentes, secretos y Knowledge Base.
- Twilio es opcional para telefonía. WhatsApp requiere una cuenta Meta Business administrable y un número compatible.

## Preparación local

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.lock -r requirements-dev.lock
```

Para pruebas locales sin llamadas de pago:

```bash
APP_ENV=test LLM_MODO_SIMULADO=true OPENAI_API_KEY= python3 -m pytest -q
```

Para probar el endpoint local en modo simulado, levanta el servidor:

```bash
APP_ENV=local LLM_MODO_SIMULADO=true OPENAI_API_KEY= uvicorn app:app --reload
```

En otra terminal:

```bash
curl -N -X POST http://127.0.0.1:8000/v1/chat/completions \
  -H 'Authorization: Bearer oa_lucia_demo_2026_key_7f3a91' \
  -H 'Content-Type: application/json' \
  -d '{"model":"gpt-4.1-mini","stream":true,"messages":[{"role":"user","content":"¿Cómo viene mi vuelo OA1203?"}]}'
```

El resultado debe ser una secuencia de líneas `data:` con objetos `chat.completion.chunk` y terminar en `data: [DONE]`. El modo simulado sirve para comprobar el contrato SSE, no la latencia ni la integración real con OpenAI.

## Despliegue en Railway

El repositorio ya contiene `railway.json` y el Dockerfile del servicio. En el servicio existente configura o verifica:

- `APP_ENV=produccion`
- `LLM_MODO_SIMULADO=false`
- `OPENAI_API_KEY` (secreto real)
- `DEMO_API_KEY_WEB_LUCIA` (debe coincidir con la credencial demo usada por ElevenLabs)
- `DEMO_API_KEY_WEB_ANDRES`
- `DEMO_API_KEY_KIOSCO`

Railway inyecta `PORT`. El healthcheck continúa en `/ready`. No cambies el dominio ni crees un segundo servicio. Después de desplegar, verifica:

```bash
curl -i https://TU-DOMINIO.up.railway.app/health
curl -i https://TU-DOMINIO.up.railway.app/ready
```

## Variables locales para ElevenLabs

En `.env` completa:

```dotenv
ELEVENLABS_API_KEY=tu_api_key_de_elevenlabs
ORBITAIR_BASE_URL=https://TU-DOMINIO.up.railway.app
ORBITAIR_API_KEY=oa_lucia_demo_2026_key_7f3a91
ELEVENLABS_CUSTOM_MODEL_ID=gpt-4.1-mini
# Opcional: para actualizar un agente ya creado en vez de crear otro
ELEVENLABS_AGENT_ID=
# Opcional: reutilizar un secreto creado anteriormente
ELEVENLABS_SECRET_ID=
```

`ORBITAIR_API_KEY` debe ser exactamente el valor configurado en Railway como `DEMO_API_KEY_WEB_LUCIA`. El script guarda ese valor como secreto dentro del workspace de ElevenLabs; no lo imprime.

## Video 1: crear y conectar el agente

```bash
python3 scripts/l5_v1_crear_agente.py
```

El script crea un secreto `ORBITAIR_API_KEY` en ElevenLabs y luego crea un agente nuevo. Guarda el `ELEVENLABS_AGENT_ID` y el `Secret ID` que imprime. Agrégalos a `.env` para reutilizarlos en siguientes ejecuciones y no crear secretos duplicados. Para actualizar ese agente en otra ejecución, define `ELEVENLABS_AGENT_ID`.

Después, abre el agente en ElevenLabs, elige una voz en español, revisa el primer mensaje y publica la configuración. Prueba el endpoint desde terminal:

```bash
export ORBITAIR_BASE_URL=https://TU-DOMINIO.up.railway.app
export ORBITAIR_API_KEY=oa_lucia_demo_2026_key_7f3a91
bash scripts/l5_v1_probar_stream.sh
```

En ElevenLabs configura Custom LLM con la URL `https://TU-DOMINIO.up.railway.app/v1/chat/completions`. El script ya deja la URL, el modelo y el secreto referenciados en la configuración del agente.

## Video 2: latencia y Knowledge Base

Para el texto completo de grabación, consulta [GUIONES_M4_L5_VOICE_AGENTS.md](./GUIONES_M4_L5_VOICE_AGENTS.md). Los siguientes comandos son solo los pasos técnicos del demo.

Ejecuta:

```bash
bash scripts/l5_v2_medicion.sh
python3 scripts/l5_v2_cargar_knowledge_base.py
```

El primer script hace una consulta general y otra de vuelo, imprime los chunks SSE y consulta `/metrics`. El segundo crea el documento de texto. Después de cargarlo, entra a la configuración del agente, sección Knowledge Base, y adjunta `OrbitAir · Información general`.

El endpoint `/metrics` devuelve muestras acumuladas en memoria del proceso. Si Railway reinicia el servicio, el contador vuelve a cero. No es Prometheus ni una base de métricas persistente.

## Video 3: guardrails y canales

El parlamento completo para leer está en [GUIONES_M4_L5_VOICE_AGENTS.md](./GUIONES_M4_L5_VOICE_AGENTS.md).

En el agente actual, abre `https://elevenlabs.io/app/agents`, selecciona `OrbitAir · Agente de voz` y entra a `Configuración` > `Seguridad`. La pantalla muestra controles de autenticación, lista de permitidos y sobrescrituras; no muestra un editor de reglas personalizadas. No intentes crear una regla que no aparece en la interfaz. El script envía la configuración de Focus y Prompt Injection; para mostrar las instrucciones de seguridad del backend, consulta `api/voz.py` y `api/dependencias.py`.

La configuración de telefonía y WhatsApp se muestra en el panel. No son necesarias para probar los tres videos si no tienes números o cuentas disponibles.

## Seguridad y límites de la demo

- El ZIP original que se compartió incluía un `.env`; este archivo se excluye de la versión preparada. Nunca lo subas al repositorio ni compartas claves reales.
- Rota cualquier clave real que haya estado dentro de un `.env` compartido o publicado.
- Las claves demo del laboratorio no deben usarse en producción.
- Las métricas son locales al proceso y no se comparten entre réplicas.
- La sesión conversacional sigue dependiendo del contexto enviado por ElevenLabs; no se agrega persistencia nueva.
- Los datos de vuelos y equipaje son ficticios y están diseñados para la grabación.
- La Knowledge Base solo contiene información general. Los datos personales, vuelos y reservas se consultan en OrbitAir.
