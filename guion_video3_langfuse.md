# Video 3 · Monitoreo de OrbitAir con Langfuse y métricas

**Duración estimada:** 10 minutos

## Archivos que se muestran

- `api/observabilidad.py`
- `api/rutas.py`
- `api/metricas.py`
- `evals/online_report.py`
- Variables de entorno de Railway y el proyecto de Langfuse

## Preparación antes de grabar

Esta parte requiere que el código actualizado ya esté desplegado en el servicio OrbitAir existente de Railway. Configura en Railway `LANGFUSE_PUBLIC_KEY`, `LANGFUSE_SECRET_KEY` y `LANGFUSE_BASE_URL`. Usa las claves de tu proyecto de Langfuse y no las muestres en pantalla.

Después del despliegue, realiza al menos una conversación de prueba con el agente de ElevenLabs para generar una observación real.

## 1. Mostrar el reporte · 0:00–1:30

**En pantalla:** terminal en la raíz del repositorio.

```bash
python3 evals/online_report.py --hours 24
```

**Qué debe verse:** un reporte con el número de observaciones de OrbitAir, errores, advertencias y latencias p50/p95. Si también están configuradas `ORBITAIR_BASE_URL` y `ORBITAIR_API_KEY`, aparecerán las métricas locales de TTFT y duración del turno.

Los números dependen de la actividad real del agente. No reemplaces el resultado por valores inventados. Si no hay observaciones, realiza una consulta con el agente y vuelve a ejecutar el reporte.

**Texto hablado:**

“Hasta este punto ya tenemos pruebas de regresión y simulaciones de conversaciones. Pero cuando el servicio está desplegado, también necesitamos observar cómo se comporta durante su funcionamiento.

En esta parte vamos a integrar OrbitAir con Langfuse y generar un reporte desde la terminal. La idea es poder revisar cuántas peticiones se registraron, detectar errores y consultar la latencia de las respuestas.

También vamos a comparar esa información con las métricas locales que ya tenía nuestro backend para medir el tiempo hasta el primer token y la duración de cada turno.”

## 2. Revisar la instrumentación · 1:30–3:30

**En pantalla:** abrir `api/observabilidad.py`, líneas 1–37.

**Texto hablado:**

“Comencemos con el módulo de observabilidad. Este archivo es pequeño porque su responsabilidad es iniciar una observación de Langfuse sin acoplar toda la aplicación al proveedor.

En las líneas 15 a 19 se comprueba si están configuradas la clave pública y la clave secreta. Si falta alguna, se devuelve un contexto vacío. Esto es importante: Langfuse es opcional y una falta de configuración no debe impedir que OrbitAir atienda una consulta.

Entre las líneas 21 y 33 se obtiene el cliente de Langfuse y se inicia una observación llamada `orbitair.chat.completions`.

Hay una decisión de privacidad que quiero destacar. No estamos enviando el texto completo del pasajero ni sus datos de reserva. La observación registra el número de mensajes y metadatos técnicos del servicio y del canal.

Finalmente, entre las líneas 34 y 37, cualquier problema al iniciar la observación se captura y se registra como una advertencia. La observabilidad no debe tumbar el servicio principal.”

## 3. Conectar la observación con el endpoint · 3:30–5:20

**En pantalla:** abrir `api/rutas.py`, líneas 89–137.

**Texto hablado:**

“Ahora veamos dónde se utiliza esta función. Este es el endpoint `/v1/chat/completions`, el contrato compatible con Chat Completions que consume nuestro agente de ElevenLabs.

La generación de la respuesta está dentro de un generador porque trabajamos con streaming. En la línea 107 abrimos el contexto de Langfuse antes de comenzar a enviar los fragmentos de respuesta.

Mientras se genera el contenido, el código detecta cuándo aparece el primer token. Cuando termina el turno, calcula dos valores: el tiempo hasta el primer token y la duración total.

En la línea 116 esos valores se envían al módulo de métricas local. Y entre las líneas 117 y 122 actualizamos la observación de Langfuse con el estado de la petición, el TTFT y la duración.

Si ocurre un error, el bloque de las líneas 123 a 130 registra el nivel `ERROR`, el código del problema y el estado de la petición. Así podemos distinguir una petición que terminó correctamente de otra que falló durante la generación.

Con esto cada petición que pasa por el endpoint de ElevenLabs deja una observación técnica en Langfuse, siempre que las credenciales estén configuradas.”

## 4. Entender las métricas locales · 5:20–6:40

**En pantalla:** abrir `api/metricas.py`, líneas 1–39.

**Texto hablado:**

“Además de Langfuse, OrbitAir conserva un pequeño módulo de métricas en memoria.

En las líneas 9 a 12 se crean dos colas con capacidad máxima de mil muestras: una para el TTFT y otra para la duración total del turno.

La función `registrar_turno`, entre las líneas 15 y 18, agrega cada medición. Después, `resumen_metricas`, desde la línea 29, calcula los percentiles p50 y p95 y devuelve los resultados en milisegundos.

El p50 nos ayuda a entender el comportamiento típico y el p95 permite observar cuánto tardan las respuestas más lentas. No debemos mirar únicamente el promedio porque puede ocultar una cola de peticiones lentas.

Hay una limitación importante: estas métricas viven en la memoria del proceso. Si Railway reinicia la aplicación o despliega una nueva versión, las muestras se reinician. Por eso las usamos como complemento de Langfuse, no como sustituto de una plataforma de observabilidad.”

## 5. Revisar el reporte de Langfuse · 6:40–8:50

**En pantalla:** abrir `evals/online_report.py`, líneas 19–37, 40–63, 66–77 y 80–135.

**Texto hablado:**

“Ahora vamos al reporte. La función `percentil`, entre las líneas 19 y 24, calcula el percentil sobre una lista ordenada de mediciones.

La función `latencia_ms` obtiene la hora de inicio y finalización de cada observación y calcula la duración en milisegundos.

En `consultar_langfuse`, desde la línea 40, se leen las credenciales y la URL base. Después se construye un intervalo de tiempo. Por defecto, el comando consulta las últimas 24 horas, aunque podemos cambiarlo con `--hours`.

La petición se realiza al endpoint de observaciones de Langfuse. Solicitamos los campos necesarios para conocer la observación, su estado y sus marcas de tiempo. Después filtramos por el nombre `orbitair.chat.completions`, que es el nombre que asignamos cuando instrumentamos el endpoint.

La función `consultar_metricas_orbitair`, entre las líneas 77 y 88, es opcional. Si tenemos la URL de Railway y una API key válida, consulta el endpoint protegido `/metrics` del servicio. Si no configuramos esos valores, el reporte de Langfuse sigue funcionando.

Finalmente, `main`, desde la línea 91, reúne las observaciones, cuenta los errores y advertencias, calcula p50, p95 y promedio, y muestra también las métricas locales cuando están disponibles.”

**En pantalla:** volver a ejecutar el comando y señalar los valores reales obtenidos.

```bash
python3 evals/online_report.py
```

“Si queremos ampliar el intervalo de análisis, por ejemplo a tres días, ejecutamos:”

```bash
python3 evals/online_report.py --hours 72
```

## 6. Cierre · 8:50–10:00

**Texto hablado:**

“Con esta integración tenemos dos perspectivas complementarias.

Langfuse nos permite conservar y revisar observaciones de las peticiones del agente. Las métricas locales nos dan una medición directa del tiempo hasta el primer token y de la duración del turno en el proceso actual.

Esto no significa que ya tengamos un sistema completo de alertas o un análisis de costos y tokens. Lo que construimos aquí es una primera capa de observabilidad para detectar errores y entender la latencia del servicio.

La clave es que OrbitAir ya no se evalúa solamente antes de desplegarse. También podemos observar su comportamiento después del despliegue y utilizar esos datos para decidir qué debemos mejorar.”
