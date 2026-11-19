"""
Package expense_auditor: Auditoría Inteligente de Gastos para Odoo ERP.
"""

from .models import ExpenseRecord, AuditVerdict, AuditStatus, ExpenseCategory, DecisionPrimitives
from .decision_triage import DecisionTriageEngine
from .local_auditor import LocalGemmaAuditor
from .odoo_mcp import OdooExpenseMCPServer
from .orchestrator import OdooExpenseAuditorOrchestrator

__all__ = [
    "ExpenseRecord",
    "AuditVerdict",
    "AuditStatus",
    "ExpenseCategory",
    "DecisionPrimitives",
    "DecisionTriageEngine",
    "LocalGemmaAuditor",
    "OdooExpenseMCPServer",
    "OdooExpenseAuditorOrchestrator"
]
