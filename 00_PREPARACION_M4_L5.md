# Preparación · M4 L5 Voz con ElevenLabs Agents

## Propósito de la práctica

La lecture presenta los conceptos. Estos tres videos muestran la conexión real entre ElevenLabs Agents y el servicio OrbitAir que ya usamos en L1 y L2. El backend sigue siendo el responsable de identidad, herramientas y datos; ElevenLabs incorpora el canal de voz, la transcripción y la síntesis de audio.

## Duración y orden

| Video | Tema | Duración estimada |
|---|---|---:|
| 1 | Primer agente de voz conectado a OrbitAir | 9 min |
| 2 | Configuración, latencia y Knowledge Base | 9 min |
| 3 | Guardrails, telefonía y WhatsApp | 9 min |

## Qué hay que tener listo

1. Repositorio actualizado con esta versión de M4 L5.
2. Servicio OrbitAir desplegado en Railway con HTTPS.
3. Variables de producción de OrbitAir configuradas en Railway: `APP_ENV`, `LLM_MODO_SIMULADO=false`, `OPENAI_API_KEY` y las tres credenciales demo.
4. Cuenta ElevenLabs y API key con permisos para crear agentes, secretos y documentos de Knowledge Base.
5. En `.env`, completar `ELEVENLABS_API_KEY`, `ORBITAIR_BASE_URL` y `ORBITAIR_API_KEY`.
6. Twilio solo si se va a hacer una llamada telefónica real. Para WhatsApp se necesita un portfolio empresarial de Meta y un número que pueda importarse.

## Datos de demostración

- Pasajera: Lucía, `P-1001`.
- Vuelo: `OA1203`, Buenos Aires (AEP) a Lima (LIM), demorado 95 minutos, salida 14:05.
- Valija: `OA-582331`, pertenece a `P-1001`, estado `En tránsito`.
- API key: usar la credencial demo `DEMO_API_KEY_WEB_LUCIA` configurada en Railway. No usar la de Andrés.

## Preparación técnica

En el repositorio:

```bash
cp .env.example .env
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.lock -r requirements-dev.lock
```

Pruebas locales sin API de pago:

```bash
APP_ENV=test LLM_MODO_SIMULADO=true OPENAI_API_KEY= python3 -m pytest -q
```

Antes de grabar, comprobar el despliegue:

```bash
curl -i https://TU-DOMINIO.up.railway.app/health
curl -i https://TU-DOMINIO.up.railway.app/ready
```

`/health` debe devolver `200` con `{"status":"ok"}`. `/ready` debe devolver `200` con configuración y datos en estado `ok`.

Prueba el contrato SSE desde terminal:

```bash
export ORBITAIR_BASE_URL=https://TU-DOMINIO.up.railway.app
export ORBITAIR_API_KEY='VALOR_DE_DEMO_API_KEY_WEB_LUCIA'
bash scripts/l5_v1_probar_stream.sh
```

Debe aparecer una secuencia de eventos `data:` con `chat.completion.chunk`, el texto de la respuesta y el marcador final `data: [DONE]`. No se debe grabar ni mostrar ninguna clave.

## Preparación de ElevenLabs

El script del video 1 crea un secreto de workspace con el valor de `ORBITAIR_API_KEY` y después crea el agente. Si `ELEVENLABS_AGENT_ID` está definido, actualiza ese agente en lugar de crear otro. El script no selecciona una voz porque es mejor elegirla y escucharla en el panel.

```bash
python3 scripts/l5_v1_crear_agente.py
```

Guardar el `agent_id` que imprime y, si se quiere reutilizarlo:

```dotenv
ELEVENLABS_AGENT_ID=ID_DEVUELTO_POR_ELEVENLABS
ELEVENLABS_SECRET_ID=SECRET_ID_DEVUELTO_POR_ELEVENLABS
```

En ElevenLabs, abrir el agente, seleccionar una voz en español y publicar. Comprobar que el LLM aparece como Custom LLM y apunta a `/v1/chat/completions`.

Crear la Knowledge Base:

```bash
python3 scripts/l5_v2_cargar_knowledge_base.py
```

El script crea el documento. Después hay que adjuntarlo manualmente al agente desde la sección Knowledge Base. Verificar que aparece como documento disponible antes de grabar el video 2.

## Minutos y costos

- Ensayar el flujo por texto contra el backend antes de usar la voz.
- Revisar el saldo, créditos y límites actuales del workspace de ElevenLabs antes de grabar. No asumir una cantidad fija de minutos.
- Las llamadas a OpenAI desde OrbitAir tienen su propio consumo, independiente del consumo de voz de ElevenLabs.
- Los Custom Guardrails también pueden generar consumo adicional. Para la grabación, activar solo la regla necesaria y desactivarla al terminar.
- Twilio y Meta pueden facturar sus propios servicios, por separado de ElevenLabs.

## Cuidado con los datos

Todos los pasajeros, vuelos y valijas del repo son ficticios. No grabar con datos personales reales. El `.env` no se incluye en el ZIP preparado; mantenerlo fuera de Git.
