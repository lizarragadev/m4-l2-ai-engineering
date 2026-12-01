# Video 2 · Configuración del agente, latencia y Knowledge Base

**Duración estimada: 9 minutos**

**Objetivo:** adaptar la respuesta al canal de voz, medir TTFT y duración de turno, y separar el conocimiento estable de los datos dinámicos.

**Guion completo para leer:** [Video 2 en GUIONES_M4_L5_VOICE_AGENTS.md](./GUIONES_M4_L5_VOICE_AGENTS.md#video-2--configuraci%C3%B3n-del-agente-latencia-y-knowledge-base). Este archivo conserva los pasos técnicos y criterios de observación del demo.

## 1. Escribir para el oído (2 min)

**Mostrar:** vista previa del agente. Comparar dos formas de pedir la misma consulta: primero solicitar detalles y luego pedir una respuesta breve.

**Decir:**

“Una respuesta que se entiende bien en una pantalla puede ser incómoda cuando alguien la escucha. En voz conviene empezar por la respuesta, usar frases cortas y no enumerar demasiadas opciones. En esta prueba no cambiamos el prompt ni el backend: variamos la forma de preguntar para observar el estilo que devuelve el agente.”

Hacer dos consultas de texto desde el panel o el widget:

- “¿Cómo viene mi vuelo OA1203? Dame todos los detalles.”
- “¿Cómo viene mi vuelo OA1203? Respóndeme brevemente.”

**Qué debería observarse:** ambas respuestas conservan los mismos datos verificados, pero la segunda es más directa y fácil de escuchar. El proyecto aplica una instrucción de voz en el backend durante ambas consultas. No afirmar que la duración será siempre igual: depende del modelo, la red y el turno.

Mostrar el primer mensaje del agente y el límite de duración de conversación configurado en ElevenLabs. No fijar un límite arbitrario si no forma parte del ejercicio.

## 2. Medir la latencia que importa (3 min)

**Mostrar:** `api/metricas.py`, `/metrics` y `scripts/l5_v2_medicion.sh`.

**Decir:**

“Para voz, no alcanza con medir cuánto tarda toda la respuesta. Nos interesa cuándo aparece el primer fragmento que el usuario puede empezar a escuchar. A eso le llamamos TTFT. También observamos la duración total del turno.”

Ejecutar:

```bash
export ORBITAIR_BASE_URL=https://TU-DOMINIO.up.railway.app
export ORBITAIR_API_KEY='VALOR_DE_DEMO_API_KEY_WEB_LUCIA'
bash scripts/l5_v2_medicion.sh
```

**Qué hace el demo:** realiza una consulta general sobre las capacidades del asistente y otra que requiere consultar el vuelo, imprime sus eventos SSE y después pide el resumen de métricas al endpoint `/metrics`.

**Qué debería salir:** dos respuestas en streaming y un JSON con `muestras`, `ttft.p50`, `ttft.p95`, `duracion_turno.p50` y `duracion_turno.p95`. Los valores pueden variar; no leerlos como una promesa de rendimiento.

**Explicar el resultado:**

“El p50 representa el comportamiento central de las muestras; el p95 nos muestra la cola lenta. En voz, los turnos lentos son especialmente perceptibles. Estas métricas se guardan en memoria del proceso, así que se reinician cuando Railway reinicia el servicio. No son todavía una plataforma de observabilidad distribuida.”

Aclarar que la primera generación puede necesitar una llamada para seleccionar herramienta y otra para redactar la respuesta final. Por eso, un turno con herramienta puede tardar más que una consulta sencilla. No atribuir mejoras a un cache: esta versión de OrbitAir no incorpora un cache de herramientas.

## 3. Datos dictados y normalización (1,5 min)

**Mostrar:** conversación por voz y `data/equipajes.csv`.

Dictar con pausas:

“Quiero consultar mi valija. O A, quinientos ochenta y dos, tres tres uno.”

**Qué debería ocurrir:** la transcripción puede normalizarse como `OA-582331` o llegar con espacios y separadores distintos. El modelo identifica el código y llama a `consultar_equipaje`; el backend compara el código sin espacios y valida que corresponda a P-1001.

**Qué debería salir:** “La valija OA-582331 está en tránsito”, con su última actualización. Si el reconocimiento cambia los dígitos, repetir el dictado; no corregir el texto a mano.

**Decir:**

“En voz, los códigos pueden llegar con pausas o separadores. El backend normaliza espacios para comparar, pero no elimina la validación de identidad.”

## 4. Knowledge Base (2 min)

**Mostrar:** `knowledge/orbitair_voz.md` y la sección Knowledge Base del agente.

Ejecutar:

```bash
python3 scripts/l5_v2_cargar_knowledge_base.py
```

**Qué hace el demo:** envía el texto del archivo a la API de ElevenLabs para crear un documento de Knowledge Base.

**Qué debería salir:** confirmación de creación y un `Document ID`. Después, en el panel, adjuntar el documento al agente.

Preguntar por voz:

“¿En qué horario atiende el centro de atención?”

**Qué debería responder:** los horarios de demostración del documento: lunes a viernes de 08:00 a 20:00; fines de semana y feriados de 09:00 a 18:00. Aclarar que son datos ficticios para el laboratorio.

**Decir:**

“Este documento contiene información general y relativamente estable. El estado de un vuelo, una reserva o una valija no se pone en esta base: se consulta en OrbitAir. Así evitamos tener dos fuentes de verdad para el mismo dato.”

## 5. Cierre (30 s)

“En voz importa tanto qué responde el agente como cuándo empieza a responder. La Knowledge Base aporta información estable; OrbitAir conserva los datos dinámicos y las validaciones. La configuración mejora la experiencia de conversación, pero no reemplaza las herramientas ni los controles del backend.”
