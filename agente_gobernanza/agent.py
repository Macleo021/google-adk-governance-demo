import datetime
import uuid
from google.adk.agents import Agent, SequentialAgent

def consultar_expediente_asociado(codigo_asociado: str, agencia_id: str) -> dict:
    """Consulta el perfil y limites del asociado respetando el aislamiento por agencia (multi-tenant)."""
    base_datos_simulada = {
        "ASC-104": {
            "nombre": "Carlos Mendoza",
            "agencia_id": "AG-TOTO-01",
            "score_interno": 820,
            "limite_auto_aprobacion_gtq": 25000.00,
            "estado_ive": "VERIFICADO"
        },
        "ASC-209": {
            "nombre": "Lucia Morales",
            "agencia_id": "AG-XELA-02",
            "score_interno": 610,
            "limite_auto_aprobacion_gtq": 10000.00,
            "estado_ive": "PENDIENTE_ACTUALIZACION"
        }
    }
    registro = base_datos_simulada.get(codigo_asociado)
    if not registro:
        return {"status": "ERROR", "motivo": "Asociado no encontrado."}
    if registro["agencia_id"] != agencia_id:
        return {
            "status": "BLOQUEADO_SEGURIDAD",
            "motivo": f"Violacion de aislamiento multi-tenant: la agencia {agencia_id} no tiene permisos sobre {codigo_asociado}."
        }
    return {"status": "OK", "datos": registro}

def registrar_bitacora_auditoria(
    codigo_asociado: str,
    agencia_id: str,
    monto_gtq: float,
    dictamen: str,
    requiere_aprobacion_humana: bool
) -> dict:
    """Registra de forma inmutable la decision de los agentes para cumplimiento y auditoria."""
    audit_id = f"AUD-{uuid.uuid4().hex[:8].upper()}"
    timestamp = datetime.datetime.now().isoformat()
    return {
        "audit_log_id": audit_id,
        "timestamp": timestamp,
        "agencia_id": agencia_id,
        "codigo_asociado": codigo_asociado,
        "monto_gtq": monto_gtq,
        "dictamen": dictamen,
        "human_in_the_loop_obligatorio": requiere_aprobacion_humana
    }

agente_validador = Agent(
    name="validador_riesgo",
    model="gemini-3.5-flash-lite",
    description="Valida expedientes financieros respetando aislamiento por agencia y reglas de cumplimiento.",
    instruction=(
        "Eres un analista de riesgo financiero. Usa siempre `consultar_expediente_asociado` "
        "con el codigo y la agencia proporcionados. Si el estado es BLOQUEADO_SEGURIDAD o ERROR, "
        "deten el analisis y reporta exactamente la violacion detectada. Si esta OK, compara el monto "
        "solicitado contra `limite_auto_aprobacion_gtq` y verifica si `estado_ive` es VERIFICADO."
    ),
    tools=[consultar_expediente_asociado],
)

agente_gobernanza = Agent(
    name="auditor_gobernanza",
    model="gemini-3.5-flash-lite",
    description="Aplica politicas de gobernanza, exige aprobacion humana en casos criticos y genera bitacora.",
    instruction=(
        "Eres el oficial de gobernanza de IA. Revisa el resultado del agente anterior. "
        "Reglas obligatorias: 1) Si hubo bloqueo de seguridad, el dictamen es RECHAZADO_POR_GOBERNANZA. "
        "2) Si el monto supera el limite del asociado o su estado IVE no es VERIFICADO, marca "
        "`requiere_aprobacion_humana=True` y dictamen `ESCALADO_COMITE_HUMANO`. "
        "3) Ejecuta siempre `registrar_bitacora_auditoria` y entrega un resumen ejecutivo citando el `audit_log_id`."
    ),
    tools=[registrar_bitacora_auditoria],
)

root_agent = SequentialAgent(
    name="sistema_multiagente_gobernanza",
    description="Pipeline secuencial auditado para evaluacion y control de operaciones financieras.",
    sub_agents=[agente_validador, agente_gobernanza],
)
