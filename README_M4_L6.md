# M4 · L6 Evals de producción e integración final

Esta práctica extiende el OrbitAir API de L1-L5. Se reutiliza el mismo backend de FastAPI desplegado en Railway y el mismo agente Custom LLM de ElevenLabs. No se crea otro servicio ni se cambia el dominio.

## Qué se agrega

- `evals/regression/orbitair.yaml`: casos de regresión reproducibles.
- `evals/run_regression.py`: ejecuta los casos localmente en modo simulado y sin consumir llamadas al LLM.
- `evals/run_simulations.py`: crea y ejecuta pruebas de simulación en el framework actual de ElevenLabs.
- `evals/online_report.py`: consulta observaciones de Langfuse y las métricas locales de OrbitAir.
- `api/observabilidad.py`: registra una observación de Langfuse por petición al endpoint Custom LLM, sin almacenar el texto de la conversación.

## 1. Preparar el entorno

Usa Python 3.12. No copies credenciales dentro del repositorio. Crea el archivo local desde la plantilla:

**Seguridad:** no compartas ni subas `.env`. Si ese archivo ya se incluyó en un ZIP compartido, revoca las claves reales que contenía y actualiza los secretos en Railway.

```bash
cp .env.example .env
```

Completa en `.env` las variables que correspondan:

```dotenv
# Credenciales ya utilizadas por el agente de ElevenLabs
ELEVENLABS_API_KEY=
ELEVENLABS_AGENT_ID=

# Langfuse
LANGFUSE_PUBLIC_KEY=
LANGFUSE_SECRET_KEY=
LANGFUSE_BASE_URL=https://cloud.langfuse.com

# Servicio OrbitAir desplegado
ORBITAIR_BASE_URL=https://TU-DOMINIO.up.railway.app
ORBITAIR_API_KEY=
```

Instala dependencias:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.lock -r requirements-dev.lock
```

## 2. Video 1: regresión como gate de CI

Desde la raíz del repositorio:

```bash
python3 evals/run_regression.py
```

La suite cubre salud, readiness, autenticación, consulta del vuelo OA1203, consulta de equipaje de Lucía y protección de datos entre pasajeros. También prueba directamente que la reserva B8NN4C se rechaza para P-1001 y se autoriza para P-1002.

La ejecución local usa `LLM_MODO_SIMULADO=true`; no llama a OpenAI ni a ElevenLabs. En el workflow de GitHub Actions, esta suite corre después de `pytest`. El job de imagen y el deploy dependen de que el job `test` termine correctamente.

Para ejecutar las pruebas unitarias existentes:

```bash
APP_ENV=test LLM_MODO_SIMULADO=true OPENAI_API_KEY= python3 -m pytest -q
```

## 3. Video 2: simulaciones del agente ElevenLabs

El script usa el framework de Agent Testing de ElevenLabs para crear y ejecutar escenarios de simulación sobre el agente existente.

Antes de ejecutarlo, confirma que `ELEVENLABS_AGENT_ID` identifica el agente de L5 y que el agente sigue conectado al servicio OrbitAir de Railway.

```bash
python3 evals/run_simulations.py
```

La primera ejecución crea tres pruebas: consulta del vuelo OA1203, consulta de equipaje OA-582331 y rechazo de acceso a la reserva ajena B8NN4C. Guarda sus identificadores en `evals/.simulation_ids.json` para reutilizarlos. Este archivo está ignorado por Git.

Para crear nuevas pruebas en ElevenLabs:

```bash
python3 evals/run_simulations.py --recreate
```

Para repetir cada escenario dos veces:

```bash
python3 evals/run_simulations.py --repeat 2
```

Estas simulaciones sí utilizan el servicio de ElevenLabs y el backend desplegado. Pueden consumir créditos y ejecutar llamadas reales al modelo. Revisa el resultado y el transcript en **ElevenLabs → Agents → Tests / Test Invocations**; no te quedes únicamente con el estado global.

## 4. Video 3: observabilidad y métricas

La API genera una observación `orbitair.chat.completions` en Langfuse por cada petición al endpoint Custom LLM. Por privacidad, la traza guarda el número de mensajes y metadatos técnicos, no el texto completo del pasajero ni los datos de su reserva.

Configura `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` y `LANGFUSE_BASE_URL` en las variables del servicio existente de Railway. Mantén las claves como secretos. Después de actualizar el código, despliega el mismo servicio para activar la instrumentación.

Haz al menos una consulta con el agente y luego ejecuta:

```bash
python3 evals/online_report.py
```

Por defecto consulta las últimas 24 horas. Para ampliar la ventana:

```bash
python3 evals/online_report.py --hours 72
```

El reporte muestra volumen de observaciones, errores, advertencias y percentiles de latencia. Si están configuradas `ORBITAIR_BASE_URL` y `ORBITAIR_API_KEY`, también consulta `/metrics` para mostrar TTFT y duración de turno p50/p95.

## Límites que deben explicarse en el video

- Las métricas de `/metrics` viven en memoria del proceso y se reinician cuando Railway reinicia o despliega la aplicación.
- Langfuse conserva las observaciones según la configuración y el plan del proyecto.
- La suite de regresión local es determinista; las simulaciones de ElevenLabs son evaluaciones de conversaciones y pueden variar entre ejecuciones.
- La integración de Langfuse es opcional. Si las claves no están configuradas, OrbitAir sigue respondiendo, pero no enviará trazas.
- No se debe mostrar `.env`, claves API, tokens ni secretos durante la grabación.
