import json
import logging
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from api.modelos import ConsultaIn, RespuestaOut
from api.dependencias import obtener_cliente, obtener_servicio, obtener_sesion
from api.agente import ejecutar_agente
from api.streaming import evento_sse, correr_en_hilo, iterar_eventos
from api.errores_http import ErrorHTTP, traducir_error
from api.observabilidad import actualizar_traza, trazar_turno

router = APIRouter()
logger = logging.getLogger("orbitair")


@router.post("/v1/consultas", response_model=RespuestaOut)
def crear_consulta(datos: ConsultaIn, cliente: dict = Depends(obtener_cliente),
                   servicio=Depends(obtener_servicio)):
    sesion_id, historial = obtener_sesion(datos.sesion_id, cliente)
    try:
        resultado = ejecutar_agente(servicio, datos.mensaje, cliente["pasajero_id"], historial)
    except Exception as exc:
        raise traducir_error(exc) from exc
    return RespuestaOut(respuesta=resultado["respuesta"], sesion_id=sesion_id,
                        derivado=resultado["derivado"])


@router.get("/v1/consultas/stream")
async def stream_consulta(mensaje: str, sesion_id: str | None = None,
                          forzar_error: bool = False,
                          cliente: dict = Depends(obtener_cliente),
                          servicio=Depends(obtener_servicio)):
    id_sesion, historial = obtener_sesion(sesion_id, cliente)

    if forzar_error:
        async def generar_error_demo():
            yield evento_sse("inicio", {"tipo": "inicio", "mensaje": "Consulta recibida"})
            yield evento_sse("error", {"error": {"codigo": "ERROR_STREAM",
                "mensaje": "Error de demostración después del primer evento.",
                "request_id": "stream-request"}})
        return StreamingResponse(generar_error_demo(), media_type="text/event-stream",
                                 headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

    cola, futuro = correr_en_hilo(ejecutar_agente, servicio, mensaje,
                                  cliente["pasajero_id"], historial)

    async def generar():
        async for elemento in iterar_eventos(cola, futuro):
            if "_error" in elemento:
                error = traducir_error(elemento["_error"])
                yield evento_sse("error", {"error": {"codigo": error.codigo,
                    "mensaje": error.mensaje, "request_id": "stream-request"}})
                return
            if "_resultado" in elemento:
                resultado = elemento["_resultado"]
                yield evento_sse("fin", {"respuesta": resultado["respuesta"],
                                          "sesion_id": id_sesion,
                                          "derivado": resultado["derivado"]})
                return
            yield evento_sse(elemento["tipo"], elemento)
    return StreamingResponse(generar(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.get("/v1/tokens/stream")
def stream_tokens(mensaje: str, cliente: dict = Depends(obtener_cliente),
                        servicio=Depends(obtener_servicio)):
    if servicio.client is None:
        raise ErrorHTTP(503, "IA_NO_CONFIGURADA", "Configura OPENAI_API_KEY para usar el modelo.")
    def generar_tokens():
        try:
            respuesta = servicio.client.chat.completions.create(
                model=servicio.model,
                messages=[{"role": "system", "content": "Responde en español y de forma breve."},
                          {"role": "user", "content": mensaje}],
                stream=True,
            )
            for fragmento in respuesta:
                contenido = fragmento.choices[0].delta.content
                if contenido:
                    paquete = {"choices": [{"delta": {"content": contenido}}]}
                    yield f"data: {json.dumps(paquete, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"
        except Exception as exc:
            error = traducir_error(exc)
            yield evento_sse("error", {"error": {"codigo": error.codigo, "mensaje": error.mensaje}})
    return StreamingResponse(generar_tokens(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.post("/v1/chat/completions")
def chat_completions_compatible(payload: dict, cliente: dict = Depends(obtener_cliente),
                               servicio=Depends(obtener_servicio)):
    """Contrato Chat Completions en SSE requerido por ElevenLabs Custom LLM."""
    import time
    from api.metricas import registrar_turno
    from api.voz import generar_chunks

    if payload.get("stream") is False:
        raise ErrorHTTP(400, "STREAM_REQUERIDO", "Este endpoint requiere stream=true.")
    messages = payload.get("messages")
    if not isinstance(messages, list):
        raise ErrorHTTP(400, "MENSAJES_INVALIDOS", "El campo messages debe ser una lista.")

    inicio = time.perf_counter()

    def generar():
        primer_token = None
        traza = trazar_turno(len(messages))
        try:
            for paquete in generar_chunks(servicio, messages, cliente["pasajero_id"]):
                if '"content"' in paquete and primer_token is None:
                    primer_token = time.perf_counter()
                yield paquete
            fin = time.perf_counter()
            ttft = ((primer_token or fin) - inicio) * 1000
            duracion = (fin - inicio) * 1000
            registrar_turno(ttft, duracion)
            actualizar_traza(traza, output={
                "status": "ok",
                "ttft_ms": round(ttft, 2),
                "duration_ms": round(duracion, 2),
            })
        except Exception as exc:
            body = getattr(exc, "body", None)
            provider_error = body.get("error") if isinstance(body, dict) else None
            if not isinstance(provider_error, dict):
                provider_error = body if isinstance(body, dict) else {}
            provider_code = provider_error.get("code") if isinstance(provider_error, dict) else None
            provider_type = provider_error.get("type") if isinstance(provider_error, dict) else None
            if not isinstance(provider_code, str):
                provider_code = None
            if not isinstance(provider_type, str):
                provider_type = None
            logger.error(
                "Fallo en /v1/chat/completions: tipo=%s status_code=%s "
                "provider_code=%s provider_type=%s",
                type(exc).__name__,
                getattr(exc, "status_code", None),
                provider_code,
                provider_type,
            )
            error = traducir_error(exc)
            actualizar_traza(
                traza,
                level="ERROR",
                status_message=error.codigo,
                output={"status": "error", "error_code": error.codigo},
            )
            payload_error = {"error": {"message": error.mensaje, "type": "server_error",
                                        "code": error.codigo}}
            yield f"data: {json.dumps(payload_error, ensure_ascii=False)}\n\n"
            yield "data: [DONE]\n\n"

    return StreamingResponse(generar(), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@router.get("/metrics", tags=["Observabilidad"])
def metrics(cliente: dict = Depends(obtener_cliente)):
    """Resumen JSON de latencia del proceso para la demostración del módulo."""
    from api.metricas import resumen_metricas
    return resumen_metricas()
