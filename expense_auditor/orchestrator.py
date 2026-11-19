"""
Orquestador híbrido de auditoría de gastos: Sistema 1 + IA Local + MCP Odoo.
Autor: Rodrigo Ernesto Hernández Buitrago (4Ruy.com)
Licencia: MIT
"""

import time
from typing import Dict, Any, List
from .models import ExpenseRecord, AuditVerdict, AuditStatus, ExpenseCategory
from .decision_triage import DecisionTriageEngine
from .local_auditor import LocalGemmaAuditor
from .odoo_mcp import OdooExpenseMCPServer


class OdooExpenseAuditorOrchestrator:
    """
    Orquestador que combina la velocidad de los Modelos de Decisión con
    la profundidad y privacidad del modelo local Gemma 4 y la seguridad de MCP.
    """

    def __init__(self, mcp_server: OdooExpenseMCPServer, triage_engine: DecisionTriageEngine, local_auditor: LocalGemmaAuditor):
        self.mcp = mcp_server
        self.triage = triage_engine
        self.local_auditor = local_auditor

    def process_expense(self, record: ExpenseRecord) -> AuditVerdict:
        """
        Ejecuta el ciclo de vida completo de auditoría para un gasto de Odoo.
        """
        t_start = time.perf_counter()
        audit_trail: List[str] = []

        # Paso 1: Comprobación de duplicados mediante MCP
        is_duplicate = self.mcp.odoo_check_duplicate(record)
        if is_duplicate:
            audit_trail.append("ALERTA MCP: Gasto duplicado detectado con mismo importe, comercio y fecha.")
            self.mcp.odoo_flag_for_review(record.id, "Rechazo por duplicidad de gasto", reject=True)
            latency = (time.perf_counter() - t_start) * 1000
            return AuditVerdict(
                expense_id=record.id,
                status=AuditStatus.REJECTED,
                category=ExpenseCategory.NON_REIMBURSABLE,
                risk_score=10,
                requires_human_approval=False,
                justification_notes="Rechazo automático por duplicidad: El recibo ya fue presentado previamente por el empleado.",
                tokens_consumed=0,
                execution_time_ms=round(latency, 2),
                audit_trail=audit_trail
            )

        # Paso 2: Triage ultra-rápido de Sistema 1 (Gemini Decision 1 / Jev)
        triage_verdict = self.triage.evaluate_expense(record)
        audit_trail.append(
            f"Triage Sistema 1: Categoría={triage_verdict.category_choice.value}, "
            f"Riesgo={triage_verdict.risk_score}/10, CumplePolítica={triage_verdict.policy_compliant_noul} "
            f"({triage_verdict.latency_ms} ms, 0 tokens)"
        )

        # Paso 3: Vía Rápida (Fast Path) para gastos limpios y rutinarios
        if triage_verdict.policy_compliant_noul and triage_verdict.risk_score <= 3:
            approval_msg = f"Aprobación rápida por IA: Gasto rutinario verificado dentro de política (${record.amount:.2f})."
            self.mcp.odoo_approve_expense(record.id, approval_msg)
            audit_trail.append("VÍA RÁPIDA: Aprobación directa en Odoo sin generar tokens de lenguaje.")
            latency = (time.perf_counter() - t_start) * 1000

            return AuditVerdict(
                expense_id=record.id,
                status=AuditStatus.APPROVED,
                category=triage_verdict.category_choice,
                risk_score=triage_verdict.risk_score,
                requires_human_approval=False,
                justification_notes=approval_msg,
                tokens_consumed=0,
                execution_time_ms=round(latency, 2),
                audit_trail=audit_trail
            )

        # Paso 4: Escalación a la Skill Local (Gemma 4 on-premise) para análisis profundo y privado
        audit_trail.append("ESCALACIÓN LOCAL: Gasto con riesgo o exceso de límite derivado a Gemma 4.")
        local_result = self.local_auditor.audit_complex_case(record, triage_verdict)

        if local_result["status"] == AuditStatus.REJECTED:
            self.mcp.odoo_flag_for_review(record.id, local_result["justification"], reject=True)
            audit_trail.append("Odoo MCP: Gasto marcado como RECHAZADO con justificación formal adjunta.")
        else:
            self.mcp.odoo_flag_for_review(record.id, local_result["justification"], reject=False)
            audit_trail.append("Odoo MCP: Gasto marcado como REQUIERE REVISIÓN HUMANA en Odoo.")

        latency = (time.perf_counter() - t_start) * 1000

        return AuditVerdict(
            expense_id=record.id,
            status=local_result["status"],
            category=triage_verdict.category_choice,
            risk_score=triage_verdict.risk_score,
            requires_human_approval=local_result["requires_human"],
            justification_notes=local_result["justification"],
            tokens_consumed=local_result["tokens_consumed"],
            execution_time_ms=round(latency, 2),
            audit_trail=audit_trail
        )
