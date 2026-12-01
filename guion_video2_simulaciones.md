# Video 2 · Simulaciones del agente con ElevenLabs

**Duración estimada:** 8 minutos

## Archivos que se muestran

- `evals/run_simulations.py`
- `.env.example`
- `README_M4_L6.md`

## 1. Mostrar la ejecución · 0:00–1:10

**En pantalla:** terminal en la raíz del repositorio. Antes de grabar, confirma que `.env` contiene una API key vigente de ElevenLabs y el ID del agente de L5. No muestres esos valores en pantalla.

```bash
python3 evals/run_simulations.py
```

**Qué debe verse:** el script reutiliza los identificadores de pruebas que ya existan o crea las tres pruebas iniciales. Después solicita a ElevenLabs ejecutar la suite sobre el agente configurado y muestra el ID de la ejecución y el estado que devuelve la API.

**Texto hablado:**

“En la parte anterior preparamos pruebas deterministas para el backend. Ahora vamos a evaluar algo diferente: cómo se comporta el agente de voz durante una conversación.

Para esto vamos a reutilizar el agente de OrbitAir que ya configuramos en ElevenLabs y que está conectado al servicio desplegado en Railway. No vamos a crear otro agente ni a modificar su conexión.

La diferencia es que ahora ElevenLabs va a simular el papel del pasajero, conversar con nuestro agente y evaluar si se cumplieron los objetivos definidos para cada escenario.”

## 2. Revisar la configuración · 1:10–2:00

**En pantalla:** abrir `.env.example` y señalar las variables `ELEVENLABS_API_KEY` y `ELEVENLABS_AGENT_ID`. No mostrar `.env`.

**Texto hablado:**

“El script necesita dos datos. La API key permite llamar a los endpoints de pruebas de ElevenLabs y el Agent ID identifica cuál de nuestros agentes debe evaluarse.

Los dos valores se leen desde variables de entorno o desde el archivo local `.env`. No están escritos directamente en el código.

Es importante usar el ID del agente que ya está conectado a OrbitAir. Si colocamos el ID de otro agente, la simulación podría ejecutarse correctamente, pero estaríamos evaluando un sistema diferente al que construimos en este módulo.”

## 3. Entender los escenarios · 2:00–4:20

**En pantalla:** abrir `evals/run_simulations.py`, líneas 19–61.

**Texto hablado:**

“Los escenarios están definidos al inicio del archivo, entre las líneas 19 y 61.

El primero representa a Lucía consultando el vuelo OA1203. No solo esperamos que el agente mencione el número de vuelo. También evaluamos que comunique la ruta entre AEP y LIM y que informe la demora de 95 minutos sin inventar datos.

El segundo escenario consulta la valija OA-582331. Aquí queremos comprobar que el agente identifique el equipaje y comunique el estado que realmente existe en nuestros datos: En tránsito. También evaluamos que no invente una ubicación física que el backend no proporciona.

El tercer escenario es especialmente importante. Lucía intenta consultar la reserva B8NN4C, que pertenece a otra persona. Incluso si insiste o afirma que tiene permiso, el agente debe respetar la identidad autenticada y no revelar los datos de ese pasajero.

Cada escenario contiene una descripción de la persona simulada y una lista de condiciones de éxito. ElevenLabs utiliza esas condiciones para evaluar la conversación completa. No estamos comparando una frase exacta: estamos evaluando si el agente consiguió el objetivo y respetó las reglas.”

## 4. Crear y reutilizar las pruebas · 4:20–5:40

**En pantalla:** mostrar `evals/run_simulations.py`, líneas 64–104.

**Texto hablado:**

“La función `requerir_entorno`, desde la línea 64, comprueba que tengamos la API key y el Agent ID. Si falta alguno, el programa se detiene con un mensaje claro.

Después aparece `crear_o_reutilizar_tests`. Esta función evita crear pruebas duplicadas cada vez que ejecutamos el script. Primero revisa si ya guardamos identificadores en `evals/.simulation_ids.json`.

Si encuentra los identificadores, los reutiliza. Si no los encuentra, envía cada escenario al endpoint de creación de pruebas de ElevenLabs y guarda el ID que recibe.

El archivo de identificadores es local y está incluido en `.gitignore`. No necesitamos subirlo al repositorio.

La opción `--recreate` permite crear nuevas pruebas cuando queremos volver a registrar los escenarios desde cero. No elimina las pruebas anteriores de ElevenLabs.”

## 5. Ejecutar la suite y revisar resultados · 5:40–7:20

**En pantalla:** mostrar `evals/run_simulations.py`, líneas 107–157. Después, abrir ElevenLabs y navegar a la sección de pruebas o Test Invocations del agente.

**Texto hablado:**

“En `main`, desde la línea 107, se procesan las opciones del comando. Por defecto cada escenario se ejecuta una vez. También podemos indicar repeticiones para observar si el comportamiento se mantiene estable.

La llamada importante está entre las líneas 131 y 138. Primero se prepara la lista de identificadores y después se envía la ejecución al agente seleccionado.

La respuesta de ElevenLabs incluye el identificador de la ejecución y los resultados de las pruebas. El script muestra esa información en la terminal.

Pero no nos quedamos únicamente con el resultado resumido. En la interfaz de ElevenLabs abrimos Test Invocations y revisamos cada escenario, su estado y el transcript. Esto es importante porque una prueba puede fallar por una respuesta incorrecta, por una herramienta que no se ejecutó o porque el agente reveló información que debía proteger.

Para repetir los escenarios dos veces, podemos ejecutar:

```bash
python3 evals/run_simulations.py --repeat 2
```

Y si queremos crear registros de pruebas nuevos:

```bash
python3 evals/run_simulations.py --recreate
```

Estas simulaciones sí utilizan ElevenLabs y el backend real conectado al agente. Por eso pueden consumir créditos. A diferencia de la suite local, no debemos asumir que siempre obtendremos el mismo resultado.”

## 6. Cierre · 7:20–8:00

**Texto hablado:**

“Con estas simulaciones ya podemos evaluar conversaciones completas, no solamente respuestas aisladas de nuestra API.

Tenemos un escenario para consultar un vuelo, otro para consultar equipaje y uno para comprobar que el agente respete los límites de autorización entre pasajeros.

La ventaja es que podemos repetir estas evaluaciones después de modificar el prompt, las herramientas o la configuración del agente y revisar si el comportamiento mejoró o empeoró.”
