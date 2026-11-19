"""
Suite de pruebas unitarias automatizadas para Odoo Expense Auditor.
Cero dependencias externas: utiliza unittest estándar de Python.
Autor: Rodrigo Ernesto Hernández Buitrago (4Ruy.com)
Licencia: MIT
"""

import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from expense_auditor import (
    ExpenseRecord,
    AuditStatus,
    ExpenseCategory,
    DecisionTriageEngine,
    LocalGemmaAuditor,
    OdooExpenseMCPServer,
    OdooExpenseAuditorOrchestrator
)


class TestOdooExpenseAuditor(unittest.TestCase):

    def setUp(self):
        self.mcp = OdooExpenseMCPServer()
        self.triage = DecisionTriageEngine()
        self.local_auditor = LocalGemmaAuditor()
        self.orchestrator = OdooExpenseAuditorOrchestrator(self.mcp, self.triage, self.local_auditor)

    def test_routine_expense_fast_path(self):
        """Un gasto rutinario (taxi de $25 con recibo) debe aprobarse por Vía Rápida con 0 tokens."""
        exp = ExpenseRecord(
            id=1,
            employee_id="E-01",
            employee_name="Ana Gómez",
            expense_date="2026-11-18",
            amount=25.00,
            currency="USD",
            description="Taxi al cliente",
            merchant="City Cabs",
            receipt_attached=True
        )
        self.mcp.seed_expense(exp)
        verdict = self.orchestrator.process_expense(exp)

        self.assertEqual(verdict.status, AuditStatus.APPROVED)
        self.assertEqual(verdict.category, ExpenseCategory.TRAVEL)
        self.assertEqual(verdict.tokens_consumed, 0)
        self.assertFalse(verdict.requires_human_approval)
        self.assertEqual(self.mcp.expenses_db[1].odoo_status, "approved")

    def test_excess_amount_escalates_to_gemma(self):
        """Un gasto que excede el límite de política ($120 en almuerzo) debe derivarse a revisión."""
        exp = ExpenseRecord(
            id=2,
            employee_id="E-02",
            employee_name="Luis Ruiz",
            expense_date="2026-11-18",
            amount=120.00,
            currency="USD",
            description="Almuerzo de trabajo con directivos",
            merchant="Restaurante Central",
            receipt_attached=True
        )
        self.mcp.seed_expense(exp)
        verdict = self.orchestrator.process_expense(exp)

        self.assertEqual(verdict.status, AuditStatus.NEEDS_REVIEW)
        self.assertTrue(verdict.requires_human_approval)
        self.assertGreater(verdict.tokens_consumed, 0)
        self.assertIn("Exceso de presupuesto", verdict.justification_notes)
        self.assertEqual(self.mcp.expenses_db[2].odoo_status, "to_review")

    def test_prohibited_concept_rejected(self):
        """Un gasto con conceptos prohibidos (alcohol/bar) debe ser rechazado formalmente."""
        exp = ExpenseRecord(
            id=3,
            employee_id="E-03",
            employee_name="Pedro Soto",
            expense_date="2026-11-15",
            amount=75.00,
            currency="USD",
            description="Cerveza y copas de celebración",
            merchant="Bar & Pub Nocturno",
            receipt_attached=True
        )
        self.mcp.seed_expense(exp)
        verdict = self.orchestrator.process_expense(exp)

        self.assertEqual(verdict.status, AuditStatus.REJECTED)
        self.assertGreaterEqual(verdict.risk_score, 7)
        self.assertEqual(self.mcp.expenses_db[3].odoo_status, "rejected")

    def test_missing_receipt_rejected(self):
        """Un gasto sin recibo adjunto debe ser rechazado o marcado con alta objeción."""
        exp = ExpenseRecord(
            id=4,
            employee_id="E-04",
            employee_name="Marta Gil",
            expense_date="2026-11-17",
            amount=30.00,
            currency="USD",
            description="Almuerzo ejecutivo",
            merchant="Cafetería Plaza",
            receipt_attached=False
        )
        self.mcp.seed_expense(exp)
        verdict = self.orchestrator.process_expense(exp)

        self.assertEqual(verdict.status, AuditStatus.REJECTED)
        self.assertIn("Falta comprobante fiscal", verdict.justification_notes)

    def test_duplicate_expense_blocked_by_mcp(self):
        """Un gasto idéntico presentado dos veces debe ser interceptado por MCP antes del LLM."""
        exp1 = ExpenseRecord(
            id=5,
            employee_id="E-05",
            employee_name="Elena Paz",
            expense_date="2026-11-10",
            amount=45.00,
            currency="USD",
            description="Combustible vehículo empresa",
            merchant="Gasolinera Norte",
            receipt_attached=True
        )
        exp2 = ExpenseRecord(
            id=6,
            employee_id="E-05",
            employee_name="Elena Paz",
            expense_date="2026-11-10",
            amount=45.00,
            currency="USD",
            description="Combustible duplicado",
            merchant="Gasolinera Norte",
            receipt_attached=True
        )
        # Sembrar el primer gasto y procesarlo
        self.mcp.seed_expense(exp1)
        v1 = self.orchestrator.process_expense(exp1)
        self.assertEqual(v1.status, AuditStatus.APPROVED)

        # Sembrar el segundo gasto idéntico y verificar que se bloquea por duplicado
        self.mcp.seed_expense(exp2)
        v2 = self.orchestrator.process_expense(exp2)
        self.assertEqual(v2.status, AuditStatus.REJECTED)
        self.assertIn("duplic", v2.justification_notes.lower())
        self.assertEqual(v2.tokens_consumed, 0)


if __name__ == "__main__":
    unittest.main()
