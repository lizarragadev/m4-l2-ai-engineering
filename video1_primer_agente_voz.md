# Video 1 · Primer agente de voz conectado al backend

**Duración estimada: 9 minutos**

**Objetivo:** conectar ElevenLabs Agents con el mismo OrbitAir desplegado en Railway. La plataforma escucha y habla; el backend autentica, decide y consulta las herramientas.

## 1. Apertura y arquitectura (1 min)

**Mostrar:** el diagrama de la lecture y el servicio OrbitAir en Railway.

**Decir:**

“En las clases anteriores construimos OrbitAir como un servicio HTTP, lo desplegamos y agregamos controles alrededor del agente. Ahora vamos a incorporar voz sin mover la lógica de negocio a otra plataforma. ElevenLabs va a recibir el audio, transcribirlo y reproducir la respuesta. OrbitAir seguirá validando la identidad y consultando los datos.”

Señalar el recorrido: audio → ElevenLabs → Custom LLM → `/v1/chat/completions` → herramientas de OrbitAir → respuesta en texto → voz.

## 2. Comprobar el endpoint compatible (2 min)

**Mostrar:** `api/rutas.py`, el endpoint `/v1/chat/completions` y `api/voz.py`.

**Decir:**

“ElevenLabs necesita un contrato compatible con OpenAI Chat Completions. En este caso no alcanza con devolver un JSON normal: la respuesta tiene que ser un stream SSE. Cada fragmento viaja como una línea `data:` y la transmisión termina con `data: [DONE]`.”

Ejecutar:

```bash
export ORBITAIR_BASE_URL=https://TU-DOMINIO.up.railway.app
export ORBITAIR_API_KEY='VALOR_DE_DEMO_API_KEY_WEB_LUCIA'
bash scripts/l5_v1_probar_stream.sh
```

**Qué hace el demo:** envía una consulta autenticada al endpoint de Railway solicitando el vuelo `OA1203`. `curl -N` evita almacenar la respuesta y permite ver los fragmentos a medida que llegan.

**Qué debería salir:** varias líneas `data:` con objetos `chat.completion.chunk`, fragmentos de texto de la respuesta y al final `data: [DONE]`. La respuesta debe indicar que el vuelo está demorado 95 minutos y que su salida figura para las 14:05.

**Explicar el resultado:**

“Esto confirma dos cosas: que la API key llegó correctamente y que el endpoint devuelve el formato de streaming que espera ElevenLabs. La consulta de vuelo no la resuelve ElevenLabs: la resuelve OrbitAir con su herramienta.”

## 3. Crear el agente mediante la API (2 min)

**Mostrar:** `scripts/l5_v1_crear_agente.py` y las variables del `.env.example`, sin revelar valores.

**Decir:**

“En lugar de repetir toda la configuración a mano, dejamos un script que crea el secreto para autenticar contra OrbitAir y crea el agente en ElevenLabs. Si ya tenemos un agente, podemos pasar su ID y el mismo script lo actualiza.”

Antes de ejecutar, comprobar que están definidas `ELEVENLABS_API_KEY`, `ORBITAIR_BASE_URL` y `ORBITAIR_API_KEY`. Ejecutar:

```bash
python3 scripts/l5_v1_crear_agente.py
```

**Qué hace el demo:** crea un secreto de workspace en ElevenLabs con la credencial demo de Lucía y envía la configuración del agente con idioma español, primer mensaje y Custom LLM apuntando al endpoint público de OrbitAir.

**Qué debería salir:** mensajes indicando que se creó el secreto y el agente, el ID del secreto y una línea `ELEVENLABS_AGENT_ID=...`. El script no muestra el valor de la API key.

**Explicar el resultado:**

“El secreto es la credencial que ElevenLabs enviará al backend. El backend la reconoce como Lucía, pasajera P-1001. Esa identidad no viene de lo que la persona diga por voz ni de un campo que pueda inventar en el prompt.”

Abrir el agente en el panel, seleccionar una voz en español y publicar. Mostrar el LLM como Custom LLM y confirmar la URL.

## 4. Primera conversación por voz (3 min)

**Mostrar:** widget web de ElevenLabs y, en otra ventana, logs de Railway.

Preguntar por voz:

“¿Cómo viene mi vuelo OA1203?”

**Qué debería ocurrir:** ElevenLabs transcribe la pregunta y envía el turno al endpoint. OrbitAir selecciona `consultar_vuelo`, consulta los datos y devuelve una respuesta breve. ElevenLabs convierte el texto en audio.

**Decir:**

“Fíjense en que la respuesta hablada coincide con los datos del backend: vuelo OA1203, demora de 95 minutos y salida a las 14:05. La voz no se inventó esos valores. OrbitAir los obtuvo de su herramienta.”

Hacer una segunda consulta:

“¿Dónde está mi valija? El código es O A, quinientos ochenta y dos, tres tres uno.”

Si el reconocimiento transcribe el código como `OA-582331`, el backend consulta el archivo de equipajes. Si el reconocimiento cambia el código, repetirlo separando los grupos; no editar manualmente la transcripción para fingir que el reconocimiento acertó.

**Qué debería salir:** estado `En tránsito`. Explicar que la herramienta valida que la valija pertenezca a la identidad autenticada.

## 5. Cierre (1 min)

**Decir:**

“Ya conectamos el agente de voz al backend que venimos construyendo. ElevenLabs gestiona el canal de voz; OrbitAir mantiene la identidad, las herramientas y los datos. En el siguiente video vamos a ajustar cómo responde para el oído y medir la latencia que realmente percibe el usuario.”
