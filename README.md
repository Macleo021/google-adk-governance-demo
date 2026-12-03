# Sistema Multi-Agente con Gobernanza Financiera (Google ADK)

Prototipo de arquitectura multi-agente secuencial construido con **Google Agent Development Kit (ADK)** y **Gemini**, enfocado en cumplimiento normativo, aislamiento multi-tenant y controles *Human-in-the-Loop*.

## Arquitectura del Flujo (`SequentialAgent`)

1. **`validador_riesgo` (Agente 1):**
   - Consulta expedientes mediante una herramienta determinística en Python (`consultar_expediente_asociado`).
   - Aplica aislamiento estricto por agencia (**multi-tenant**): bloquea cualquier consulta cruzada entre sucursales no autorizadas.
   - Verifica límites de auto-aprobación y cumplimiento regulatorio (estado IVE).

2. **`auditor_gobernanza` (Agente 2):**
   - Evalúa el dictamen del primer agente bajo políticas obligatorias de gobernanza.
   - Activa escalamiento **Human-in-the-Loop** (`ESCALADO_COMITE_HUMANO`) cuando el monto supera el umbral permitido o existe alerta de cumplimiento.
   - Registra cada decisión en una bitácora de auditoría (`registrar_bitacora_auditoria`) generando un identificador único (`AUD-XXXXXXXX`).

## Casos de Prueba Validados

- **Auto-aprobación controlada:** Solicitud dentro del límite y expediente verificado -> `APROBADO_POR_GOBERNANZA`.
- **Escalamiento Human-in-the-Loop:** Solicitud que excede el umbral permitido -> `ESCALADO_COMITE_HUMANO` (`requiere_aprobacion_humana=True`).
- **Bloqueo Multi-Tenant:** Consulta de expediente desde una agencia distinta a la propietaria -> `RECHAZADO_POR_GOBERNANZA`.

## Ejecución Local

```bash
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1 | Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
cp agente_gobernanza/.env.example agente_gobernanza/.env
# Agregar GOOGLE_API_KEY en agente_gobernanza/.env
adk web

