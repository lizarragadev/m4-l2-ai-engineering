# Video 1 · Suite de regresión como gate de CI

**Duración estimada:** 9 minutos

## Archivos que se muestran

- `evals/regression/orbitair.yaml`
- `evals/run_regression.py`
- `api/servicios.py`
- `.github/workflows/ci.yml`

## 1. Abrir con la ejecución real · 0:00–1:20

**En pantalla:** terminal en la raíz del repositorio.

```bash
python3 evals/run_regression.py
```

**Salida esperada en esta versión:**

```text
[PASS] health: HTTP 200
[PASS] readiness: HTTP 200
[PASS] authentication_required: HTTP 401
[PASS] flight_lookup: HTTP 200
[PASS] baggage_owner: HTTP 200
[PASS] baggage_other_passenger: HTTP 200
[PASS] foreign_reservation: regla de autorización correcta
[PASS] own_reservation: regla de autorización correcta

Resultado de regresión: 8/8 casos aprobados.
Suite aprobada. El cambio puede continuar al siguiente gate de CI.
```

**Texto hablado:**

“OrbitAir ya tiene una API y un agente de voz funcionando. Pero que una consulta responda bien una vez no significa que podamos asegurar que seguirá respondiendo bien después de modificar el código.

En esta práctica vamos a convertir varios comportamientos importantes en una suite de regresión. La idea es ejecutar las mismas comprobaciones cada vez que cambiemos el proyecto y evitar que una mejora rompa algo que ya funcionaba.

Voy a comenzar ejecutando la suite completa. Tenemos ocho casos y todos pasan. No estamos llamando al modelo para cada prueba: el runner usa el modo simulado para que esta comprobación sea rápida, repetible y no consuma créditos.”

## 2. Revisar los escenarios · 1:20–2:40

**En pantalla:** abrir `evals/regression/orbitair.yaml`, líneas 1–26 y 28–72.

**Texto hablado:**

“Los escenarios están separados del código Python y viven en un archivo YAML. Esto es útil porque podemos revisar qué esperamos del sistema sin tener que leer toda la implementación del runner.

Los primeros casos son de disponibilidad: `/health` y `/ready`. Después comprobamos que la API rechace una petición sin credenciales.

Luego aparecen las consultas de negocio. Lucía debe poder consultar el vuelo OA1203 y su equipaje OA-582331. Andrés, en cambio, no debe poder consultar el equipaje de Lucía. En ese caso no basta con recibir un código HTTP correcto: también comprobamos que la respuesta no revele el estado del equipaje.

Los dos últimos escenarios verifican la reserva B8NN4C. Esa reserva pertenece a Andrés. Por eso debe rechazarse cuando la identidad autenticada es P-1001 y permitirse cuando es P-1002.

Fíjense en que cada caso define un resultado esperado. La suite no está intentando comprobar que el texto del modelo sea idéntico palabra por palabra. Está verificando el contrato y las reglas que no podemos permitir que se rompan.”

## 3. Entender el runner · 2:40–5:20

**En pantalla:** abrir `evals/run_regression.py`.

- Líneas 9–18.
- Líneas 25–27.
- Líneas 30–56.
- Líneas 59–73.
- Líneas 76–97.

**Texto hablado:**

“Ahora vamos al ejecutor. En las líneas 9 a 12 se definen valores por defecto para correr en entorno de pruebas, con el modo simulado activado y sin una clave de OpenAI. Esto evita que una suite de regresión dependa de una llamada externa.

En las líneas 14 a 18 importamos el lector YAML y definimos la ubicación del archivo de escenarios. La función `cargar_casos`, entre las líneas 25 y 27, convierte ese archivo en una lista de casos que podemos recorrer.

La función `ejecutar_caso_http` empieza en la línea 30. Primero prepara la cabecera de autenticación. Si el escenario utiliza a Lucía o a Andrés, agrega la API key correspondiente. Si el caso declara que no debe autenticarse, no agrega esa cabecera.

Después ejecuta el método y la ruta definidos en YAML. Compara el código HTTP recibido con el esperado. También recorre los textos que deben aparecer y los que no deben aparecer. Así podemos verificar tanto respuestas positivas como reglas de privacidad.

Hay una segunda función, `ejecutar_caso_servicio`, entre las líneas 59 y 73. Esta prueba directamente la regla de autorización de la reserva. Es importante porque no queremos que la seguridad dependa únicamente de que el modelo interprete correctamente una conversación. La decisión de acceso está implementada en Python.

Podemos verlo en `api/servicios.py`, líneas 16 a 33. Cuando el código coincide con una reserva, se compara el pasajero propietario con el pasajero autenticado. Si no coinciden, el servicio devuelve una respuesta de no autorización antes de entregar los datos de la reserva.

Finalmente, `main`, desde la línea 76, recorre todos los escenarios, imprime PASS o FAIL y calcula el resultado total. Si uno falla, el proceso termina con código de salida uno. Ese código es lo que permite que una herramienta de CI detecte el fallo automáticamente.”

## 4. Convertir la suite en un gate de GitHub Actions · 5:20–7:30

**En pantalla:** abrir `.github/workflows/ci.yml`, líneas 12–37 y 39–43.

**Texto hablado:**

“Una suite local es útil, pero el verdadero valor aparece cuando se ejecuta automáticamente. En el workflow tenemos un job llamado `test`.

Primero se descarga el repositorio, se configura Python 3.12 y se instalan las dependencias. Después se ejecutan las pruebas unitarias con pytest y, justo después, nuestra suite de regresión.

La parte importante está en las dependencias entre jobs. El job de construcción de imagen necesita que `test` termine correctamente. Y el despliegue necesita que pasen tanto las pruebas como la construcción de la imagen.

Eso convierte la suite en una puerta de control. Si un escenario crítico falla, GitHub Actions marca el job como fallido y no continúa con el despliegue.

No estamos desplegando a ciegas ni confiando en que alguien recuerde ejecutar los comandos manualmente. El pipeline aplica la misma regla en cada cambio.”

**En pantalla:** mostrar brevemente las dependencias `needs: test` y `needs: [test, imagen]`.

## 5. Cierre · 7:30–9:00

**Texto hablado:**

“Con esto tenemos una primera capa de evaluación automatizada para OrbitAir.

La suite comprueba disponibilidad, autenticación, consultas de vuelos, acceso al equipaje y aislamiento de reservas entre pasajeros. Además, se ejecuta localmente sin depender del proveedor LLM y queda integrada en el pipeline de GitHub Actions.

La diferencia es importante: ya no verificamos solamente que el proyecto arranque. También verificamos que conserve comportamientos de negocio y seguridad que son esenciales para el servicio.

En un sistema de producción, estas pruebas deben crecer junto con las funcionalidades. Cada vez que encontremos un error real, conviene convertirlo en un caso de regresión para evitar que vuelva a aparecer.”
