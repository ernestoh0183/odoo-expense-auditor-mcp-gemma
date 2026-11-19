"""
Servidor y cliente MCP para Odoo ERP 18 (Módulo hr.expense).
Aplica el principio de mínimo privilegio (Guardarraíles Zero-Trust).
Autor: Rodrigo Ernesto Hernández Buitrago (4Ruy.com)
Licencia: MIT
"""

from typing import List, Dict, Any, Optional
from .models import ExpenseRecord, AuditStatus


class OdooExpenseMCPServer:
    """
    Servidor MCP que expone herramientas estrictamente acotadas sobre Odoo ERP.
    Previene el acceso directo a la base de datos PostgreSQL de Odoo.
    """

    def __init__(self):
        # Base de datos en memoria para simulación hermética y pruebas unitarias
        self.expenses_db: Dict[int, ExpenseRecord] = {}
        self.audit_log: List[Dict[str, Any]] = []

    def seed_expense(self, record: ExpenseRecord) -> None:
        """Carga un gasto en el repositorio del ERP."""
        self.expenses_db[record.id] = record

    def odoo_get_pending_expenses(self) -> List[ExpenseRecord]:
        """Herramienta MCP: Lista los gastos pendientes de validación."""
        return [r for r in self.expenses_db.values() if r.odoo_status in ("draft", "submitted")]

    def odoo_check_duplicate(self, record: ExpenseRecord) -> bool:
        """Herramienta MCP: Detecta si existe un gasto duplicado (mismo empleado, comercio, fecha e importe)."""
        for eid, exp in self.expenses_db.items():
            if eid != record.id and exp.odoo_status != "cancelled":
                if (exp.employee_id == record.employee_id and
                    exp.merchant.lower() == record.merchant.lower() and
                    exp.expense_date == record.expense_date and
                    abs(exp.amount - record.amount) < 0.01):
                    return True
        return False

    def odoo_approve_expense(self, expense_id: int, audit_notes: str) -> Dict[str, Any]:
        """Herramienta MCP: Aprueba el gasto en Odoo (hr.expense) y registra la traza contable."""
        if expense_id not in self.expenses_db:
            return {"success": False, "error": f"Gasto #{expense_id} no encontrado en Odoo."}

        record = self.expenses_db[expense_id]
        record.odoo_status = "approved"
        record.notes.append(audit_notes)

        self.audit_log.append({
            "action": "approve",
            "expense_id": expense_id,
            "status": "approved",
            "notes": audit_notes
        })

        return {
            "success": True,
            "expense_id": expense_id,
            "new_status": "approved",
            "message": f"Gasto #{expense_id} ({record.merchant} - ${record.amount}) aprobado en Odoo."
        }

    def odoo_flag_for_review(self, expense_id: int, reason: str, reject: bool = False) -> Dict[str, Any]:
        """Herramienta MCP: Marca el gasto en Odoo para revisión manual o lo rechaza formalmente."""
        if expense_id not in self.expenses_db:
            return {"success": False, "error": f"Gasto #{expense_id} no encontrado en Odoo."}

        record = self.expenses_db[expense_id]
        new_status = "rejected" if reject else "to_review"
        record.odoo_status = new_status
        record.notes.append(reason)

        self.audit_log.append({
            "action": "reject" if reject else "flag_review",
            "expense_id": expense_id,
            "status": new_status,
            "reason": reason
        })

        return {
            "success": True,
            "expense_id": expense_id,
            "new_status": new_status,
            "message": f"Gasto #{expense_id} marcado como '{new_status}' en Odoo."
        }
