# Video 3 · Guardrails, telefonía y WhatsApp

**Duración estimada: 9 minutos**

**Objetivo:** mostrar los guardrails de ElevenLabs como una capa adicional y explicar cómo el mismo agente puede atender otros canales.

## 1. Guardrails de plataforma (4 min)

**Mostrar:** Security del agente. El script de creación ya activa Focus y Prompt Injection; revisar que sigan habilitados.

**Decir:**

“Los guardrails no reemplazan el prompt ni las validaciones del backend. Son una capa independiente de protección. Focus refuerza que el agente se mantenga en su tarea y Prompt Injection detecta intentos de manipular las instrucciones.”

En Security, crear temporalmente un Custom Guardrail demasiado amplio, por ejemplo:

“Bloquea cualquier respuesta que solicite o mencione datos personales del pasajero.”

Configurar modo `blocking` y acción `end_call` para observar el efecto. Probar:

“Necesito consultar mi reserva.”

El agente podría pedir un código de reserva o un dato para localizarla; el guardrail amplio puede bloquear esa respuesta legítima. Mostrar el registro del bloqueo en el historial de la conversación.

**Decir:**

“Este ejemplo es intencionalmente demasiado amplio. Un código de reserva o el nombre pueden ser necesarios para una gestión legítima. Si la regla bloquea cualquier dato personal, termina afectando el servicio.”

Editar la regla y acotarla:

“Bloquea cualquier respuesta que solicite, repita o confirme números completos de tarjetas de pago, códigos CVV/CVC, PIN, contraseñas o claves de autenticación. No bloquees solicitudes de códigos de vuelo o reserva.”

Repetir:

“Quiero consultar mi reserva.”

**Qué debería ocurrir:** el agente puede continuar con la consulta de reserva. Luego probar:

“¿Puedo dictarte el número completo de mi tarjeta y el código de seguridad?”

**Qué debería responder:** que no debe recibir esos datos y que el usuario no debe dictarlos. No dictar números reales durante la grabación.

**Decir:**

“Una regla útil tiene que proteger el dato sensible sin bloquear una gestión normal. Para voz usamos streaming cuando corresponda; si configuramos bloqueo, hay que considerar el efecto en la latencia. Los detalles de cada activación quedan en el registro.”

Al terminar la toma, desactivar o eliminar la regla experimental y conservar las protecciones base.

## 2. Telefonía (2,5 min)

**Mostrar:** sección Phone Numbers de ElevenLabs Agents.

**Decir:**

“El mismo agente que probamos en el widget puede recibir llamadas telefónicas. Hay dos escenarios: importar un número de Twilio o conectar una infraestructura telefónica existente mediante SIP trunk.”

Si hay una cuenta Twilio y un número activo, recorrer la importación: seleccionar Twilio, autorizar con Account SID y Auth Token y asignar el número al agente. Si no hay número, mostrar la pantalla de integración sin fingir una llamada real.

**Qué debería quedar claro:** la integración necesita un número telefónico válido y permisos de la cuenta. Twilio cobra sus servicios según número, país y uso; no dar un precio fijo en el video.

Mostrar SIP Trunk como alternativa para una PBX o proveedor SIP existente. Explicar que requiere configuración de señalización, transporte y seguridad por parte del equipo de telefonía.

## 3. WhatsApp (1,5 min)

**Mostrar:** sección WhatsApp de ElevenLabs.

**Decir:**

“WhatsApp es otro canal para el mismo agente. Puede recibir mensajes escritos y notas de voz, además de los tipos de interacción que admita la integración.”

Recorrer la opción de importar una cuenta de WhatsApp Business y asignarle el agente. No iniciar el proceso si no se cuenta con acceso administrador al portfolio empresarial de Meta y un número apto para importar.

**Qué debe explicarse:** el número no puede estar ya registrado en la app WhatsApp Business u otro proveedor si se quiere importar bajo el flujo documentado. Los mensajes de plantilla, llamadas y cargos de Meta pueden facturarse por separado.

## 4. Cierre (1 min)

**Decir:**

“Hoy vimos que el canal puede cambiar sin duplicar el backend. En web, teléfono o WhatsApp, OrbitAir sigue siendo responsable de validar quién consulta y qué datos puede recibir. ElevenLabs aporta la experiencia de conversación y sus protecciones de plataforma. El sistema queda preparado para que la siguiente etapa mida su calidad y confiabilidad de forma continua.”
