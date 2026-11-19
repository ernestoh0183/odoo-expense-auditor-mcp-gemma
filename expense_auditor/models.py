"""
Modelos de datos y contratos tipados para la auditoría de gastos en Odoo ERP.
Autor: Rodrigo Ernesto Hernández Buitrago (4Ruy.com)
Licencia: MIT
"""

from dataclasses import dataclass, field
from datetime import date
from typing import Optional, List, Dict, Any
from enum import Enum


class ExpenseCategory(str, Enum):
    MEALS = "dietas_comidas"
    TRAVEL = "transporte_movilidad"
    ACCOMMODATION = "hospedaje"
    OFFICE_SUPPLIES = "material_oficina"
    NON_REIMBURSABLE = "no_reembolsable"


class AuditStatus(str, Enum):
    APPROVED = "aprobado"
    NEEDS_REVIEW = "requiere_revision_humana"
    REJECTED = "rechazado"


@dataclass
class ExpenseRecord:
    """Representa una línea de gasto extraída de Odoo ERP (hr.expense)."""
    id: int
    employee_id: str
    employee_name: str
    expense_date: str
    amount: float
    currency: str
    description: str
    merchant: str
    receipt_attached: bool
    odoo_status: str = "draft"
    notes: List[str] = field(default_factory=list)


@dataclass
class DecisionPrimitives:
    """Salida del Sistema 1 (Gemini Decision 1 / Jev): 0 tokens de texto generado."""
    category_choice: ExpenseCategory
    risk_score: int  # 1 a 10
    policy_compliant_noul: bool  # True si cumple las reglas básicas de la política
    confidence: float
    latency_ms: float


@dataclass
class AuditVerdict:
    """Veredicto final emitido por el orquestador."""
    expense_id: int
    status: AuditStatus
    category: ExpenseCategory
    risk_score: int
    requires_human_approval: bool
    justification_notes: str
    tokens_consumed: int
    execution_time_ms: float
    audit_trail: List[str] = field(default_factory=list)
