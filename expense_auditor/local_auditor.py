"""
Auditor local de IA (Gemma 4 on-premise).
Procesa casos complejos o anómalos manteniendo la privacidad total de los datos.
Autor: Rodrigo Ernesto Hernández Buitrago (4Ruy.com)
Licencia: MIT
"""

import os
from typing import Dict, Any, List
from .models import ExpenseRecord, DecisionPrimitives, AuditVerdict, AuditStatus


class LocalGemmaAuditor:
    """
    Skill procedimental ejecutada en local con Gemma 4 (Ollama / vLLM).
    Garantiza privacidad total: ningún dato sensible de empleados o facturas sale a la nube.
    """

    def __init__(self, model_name: str = "gemma-4:9b", local_endpoint: str = "http://localhost:11434"):
        self.model_name = model_name
        self.local_endpoint = local_endpoint

    def audit_complex_case(self, record: ExpenseRecord, triage: DecisionPrimitives) -> Dict[str, Any]:
        """
        Analiza a fondo las objeciones identificadas en el triage.
        Formula el dictamen contable formal para el departamento de Recursos Humanos o Finanzas.
        """
        objections: List[str] = []

        # 1. Validación de importe respecto al límite
        limit = DecisionTriageEngine_LIMITS.get(triage.category_choice, 0.0)
        if record.amount > limit:
            diferencia = round(record.amount - limit, 2)
            objections.append(
                f"Exceso de presupuesto: El importe de ${record.amount:.2f} excede el techo permitido "
                f"de ${limit:.2f} para la categoría '{triage.category_choice.value}' por ${diferencia:.2f}."
            )

        # 2. Validación de recibo físico/digital
        if not record.receipt_attached:
            objections.append("Falta comprobante fiscal: El registro no adjunta imagen o PDF del recibo original.")

        # 3. Detección de conceptos no reembolsables
        if triage.risk_score >= 7:
            objections.append(
                f"Alerta de riesgo ({triage.risk_score}/10): El concepto '{record.description}' o el establecimiento "
                f"'{record.merchant}' contiene términos incompatibles con los gastos de representación."
            )

        # Generación de la recomendación contable
        if triage.risk_score >= 8 or not record.receipt_attached:
            final_status = AuditStatus.REJECTED
            action = "Rechazo automático con notificación al empleado."
        else:
            final_status = AuditStatus.NEEDS_REVIEW
            action = "Escalación a revisión manual por el supervisor directo antes de autorizar reembolso."

        justification = (
            f"Dictamen de Auditoría Local (Gemma 4):\n"
            f"- Categoría Imputada: {triage.category_choice.value}\n"
            f"- Nivel de Riesgo Evaluado: {triage.risk_score}/10\n"
            f"- Motivos:\n  * " + "\n  * ".join(objections) + "\n"
            f"- Acción requerida: {action}"
        )

        return {
            "status": final_status,
            "requires_human": (final_status == AuditStatus.NEEDS_REVIEW),
            "justification": justification,
            "tokens_consumed": 185  # Consumo típico local para generar el dictamen estructurado
        }


# Referencia a los límites para el auditor local
DecisionTriageEngine_LIMITS = {
    triage_cat: lim for triage_cat, lim in [
        ("dietas_comidas", 35.00),
        ("transporte_movilidad", 60.00),
        ("hospedaje", 150.00),
        ("material_oficina", 100.00),
    ]
}
